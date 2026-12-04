# services/llm_client.py
"""
腾讯混元 API 客户端（支持普通调用 + SSE 流式输出）
"""
import base64
from typing import Optional, Iterator, List, Dict
from ..config import Config
import json
import threading
import requests
import os
from ..utils.logger import get_logger

logger = get_logger(__name__)

# 模型常量
TEXT_MODEL = "hunyuan-turbos-latest"
VISION_MODEL = "hunyuan-t1-vision-20250916"


class LLMClient:
    """腾讯混元 API 客户端（固定免费版）"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 300,
    ):
        self.api_key = api_key or os.getenv("HUANYUAN_API_KEY", "")
        if not self.api_key:
            try:
                from ..config import Config

                self.api_key = getattr(Config, "HUANYUAN_API_KEY", "")
            except Exception:
                pass

        self.model = model or os.getenv("LLM_MODEL", "hunyuan-turbos-latest")
        self.base_url = base_url or os.getenv(
            "LLM_BASE_URL", "https://api.hunyuan.cloud.tencent.com/v1"
        )
        self.timeout = timeout

        if not self.api_key:
            logger.warning("HUANYUAN_API_KEY 未设置，LLM 功能将不可用")

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        image_bytes: Optional[bytes] = None,
        temperature: float = 0.7,
    ) -> str:
        """
        调用腾讯混元 API

        Args:
            prompt: 用户提示
            system_prompt: 系统提示（可选）
            image_bytes: 图片二进制数据（传入则自动走视觉模型）

        Returns:
            生成的文本
        """
        logger.info("调用混元模型")
        try:

            # 构建消息
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            # 根据是否有图片，选择模型和 content 格式
            if image_bytes:
                model = VISION_MODEL
                b64 = base64.b64encode(image_bytes).decode("utf-8")
                user_content = [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                    },
                    {"type": "text", "text": prompt},
                ]
            else:
                model = TEXT_MODEL
                user_content = prompt

            messages.append({"role": "user", "content": user_content})

            payload = {
                "model": model,
                "messages": messages,
                "stream": False,
                "temperature": temperature,
                "enable_enhancement": True,
            }

            logger.info(f"调用混元模型: {model}")
            logger.info(
                f"messages 结构: {[{k: (v[:80] + '...' if isinstance(v, str) and len(v) > 80 else v) for k, v in m.items()} for m in messages if m['role'] == 'system']}"
            )

            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=payload,
                timeout=self.timeout,
            )

            if response.status_code == 200:
                result = response.json()
                if "choices" in result and len(result["choices"]) > 0:
                    content = result["choices"][0]["message"]["content"]
                    logger.info(f"混元调用成功，返回长度: {len(content)}")
                    return content
                logger.error(f"返回格式异常: {response.text[:200]}")
            else:
                logger.error(
                    f"混元 API 错误: {response.status_code} - {response.text[:200]}"
                )
        except requests.Timeout:
            logger.error("混元 API 请求超时")
        except Exception as e:
            logger.error(f"混元调用失败: {e}")
        return ""

    def generate_with_history(
        self, messages: List[Dict], temperature: float = 0.7
    ) -> str:
        """用完整消息列表调用（支持多轮对话），返回完整回复。"""
        if not self.api_key:
            return "AI 功能暂不可用：HUANYUAN_API_KEY 未配置。"
        try:
            resp = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": False,
                },
                timeout=self.timeout,
            )
            if resp.status_code == 200:
                choices = resp.json().get("choices", [])
                if choices:
                    return choices[0]["message"]["content"]
            logger.error(f"混元多轮调用失败 {resp.status_code}: {resp.text[:200]}")
            return f"AI 服务调用失败（{resp.status_code}），请稍后重试。"
        except Exception as e:
            logger.error(f"混元多轮调用异常: {e}")
            return f"AI 服务调用异常：{e}"

    def generate_stream(
        self, messages: List[Dict], temperature: float = 0.7
    ) -> Iterator[str]:
        """
        流式调用，逐块 yield 内容片段（字符串）。
        使用 SSE 协议，每个 yield 是 LLM 生成的一小段文字。
        """
        if not self.api_key:
            yield "[错误] API Key 未配置"
            return
        try:
            resp = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": True,
                },
                timeout=self.timeout,
                stream=True,
            )
            if resp.status_code != 200:
                logger.error(f"流式调用失败 {resp.status_code}")
                yield f"[错误] 服务异常({resp.status_code})"
                return

            for raw_line in resp.iter_lines():
                if not raw_line:
                    continue
                line = (
                    raw_line.decode("utf-8")
                    if isinstance(raw_line, bytes)
                    else raw_line
                )
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    data = json.loads(payload)
                    delta = data["choices"][0]["delta"].get("content", "")
                    if delta:
                        yield delta
                except (json.JSONDecodeError, KeyError, IndexError):
                    continue
        except requests.Timeout:
            logger.error("流式请求超时")
            yield "[错误] 请求超时"
        except Exception as e:
            logger.error(f"流式调用异常: {e}")
            yield f"[错误] {e}"


# 全局单例
_llm_client: Optional[LLMClient] = None
_llm_client_lock = threading.Lock()


def get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        with _llm_client_lock:
            if _llm_client is None:
                _llm_client = LLMClient(timeout=getattr(Config, "LLM_TIMEOUT", 300))
    return _llm_client
