# services/chat_service.py
"""
对话服务：维护多轮会话历史，支持两种模式：
  1. 自由对话  —— 用户与 LLM 自由交流（流式输出）
  2. 划词分析  —— 用户在阅读材料中选中词/句，结合上下文分析

会话隔离：每个 session_id 独立存储历史，进程重启后清空。
"""
import time
import threading
import logging
from typing import List, Dict, Optional, Iterator

logger = logging.getLogger(__name__)

# 会话最大保留轮次（超出后自动裁剪旧消息，保留 system prompt）
MAX_TURNS = 20
# 会话最长空闲时间（秒），超时自动清理
SESSION_TTL = 3600
# 后台清理间隔（秒）
CLEANUP_INTERVAL = 300

LANG_NAMES = {
    "en": "英语",
    "es": "西班牙语",
    "fr": "法语",
    "ru": "俄语",
    "zh": "中文",
    "de": "德语",
    "ja": "日语",
}


# ------------------------------------------------------------------
# 会话对象
# ------------------------------------------------------------------


class ChatSession:
    def __init__(self, session_id: str, language: str = "en"):
        self.session_id = session_id
        self.language = language
        self.messages: List[Dict] = []
        self.last_active = time.time()

    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        non_sys = [m for m in self.messages if m["role"] != "system"]
        sys_msg = [m for m in self.messages if m["role"] == "system"]
        if len(non_sys) > MAX_TURNS * 2:
            non_sys = non_sys[-(MAX_TURNS * 2) :]
        self.messages = sys_msg + non_sys
        self.last_active = time.time()

    def get_messages(self) -> List[Dict]:
        return list(self.messages)

    def clear(self):
        self.messages = []
        self.last_active = time.time()

    def is_expired(self) -> bool:
        return time.time() - self.last_active > SESSION_TTL


# ------------------------------------------------------------------
# 会话管理器
# ------------------------------------------------------------------


class ChatService:
    def __init__(self):
        self._sessions: Dict[str, ChatSession] = {}
        self._lock = threading.Lock()
        self._start_cleanup_thread()

    def _start_cleanup_thread(self):
        """启动后台定时清理线程，避免每次请求时遍历所有会话"""

        def _loop():
            while True:
                time.sleep(CLEANUP_INTERVAL)
                try:
                    with self._lock:
                        expired = [
                            k for k, v in self._sessions.items() if v.is_expired()
                        ]
                        for k in expired:
                            del self._sessions[k]
                        if expired:
                            logger.info(f"清理过期会话 {len(expired)} 个")
                except Exception:
                    logger.exception("会话清理异常")

        t = threading.Thread(target=_loop, daemon=True)
        t.start()

    # ------------------------------------------------------------------
    # 会话管理
    # ------------------------------------------------------------------

    def get_or_create(self, session_id: str, language: str = "en") -> ChatSession:
        with self._lock:
            if session_id not in self._sessions:
                session = ChatSession(session_id, language)
                session.messages.append(
                    {"role": "system", "content": self._build_system_prompt(language)}
                )
                self._sessions[session_id] = session
                logger.debug(f"新建会话: {session_id} language={language}")
            return self._sessions[session_id]

    def get_history(self, session_id: str) -> List[Dict]:
        session = self._sessions.get(session_id)
        if not session:
            return []
        return [m for m in session.get_messages() if m["role"] != "system"]

    def clear_session(self, session_id: str):
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                logger.debug(f"会话已清除: {session_id}")

    # ------------------------------------------------------------------
    # 自由对话（流式）
    # ------------------------------------------------------------------

    def chat_stream(
        self,
        session_id: str,
        user_message: str,
        language: str = "en",
        doc_context: Optional[str] = None,
    ) -> Iterator[str]:
        from .llm_client import get_llm_client

        session = self.get_or_create(session_id, language)
        session.add("user", self._inject_context(user_message, doc_context))
        messages = session.get_messages()

        client = get_llm_client()
        full_reply = ""
        try:
            for chunk in client.generate_stream(messages):
                full_reply += chunk
                yield chunk
        except Exception:
            logger.exception(f"流式对话异常 session={session_id}")
            yield "[错误] 对话中断，请重试"

        if full_reply:
            session.add("assistant", full_reply)

    def chat_sync(
        self,
        session_id: str,
        user_message: str,
        language: str = "en",
        doc_context: Optional[str] = None,
    ) -> str:
        from .llm_client import get_llm_client

        session = self.get_or_create(session_id, language)
        session.add("user", self._inject_context(user_message, doc_context))

        client = get_llm_client()
        try:
            reply = client.generate_with_history(session.get_messages())
        except Exception:
            logger.exception(f"同步对话异常 session={session_id}")
            return "暂时无法回复，请稍后再试。"

        if reply:
            session.add("assistant", reply)
        return reply or "暂时无法回复，请稍后再试。"

    # ------------------------------------------------------------------
    # 划词/划句分析（结合文档上下文）
    # ------------------------------------------------------------------

    def analyze_selection(
        self,
        selected: str,
        language: str,
        sentence_context: str = "",
        paragraph_context: str = "",
        selection_type: str = "auto",
    ) -> str:
        from .llm_client import get_llm_client

        lang_name = LANG_NAMES.get(language, language)
        sel_type = self._resolve_type(selected, selection_type)
        prompt = self._build_analysis_prompt(
            selected, lang_name, sentence_context, paragraph_context, sel_type
        )
        system = self._analysis_system_prompt()

        client = get_llm_client()
        try:
            return client.generate(prompt, system_prompt=system, temperature=0.4)
        except Exception:
            logger.exception(f"划词分析异常 selected={selected!r}")
            return "分析失败，请稍后重试。"

    def analyze_selection_stream(
        self,
        selected: str,
        language: str,
        sentence_context: str = "",
        paragraph_context: str = "",
        selection_type: str = "auto",
    ) -> Iterator[str]:
        from .llm_client import get_llm_client

        lang_name = LANG_NAMES.get(language, language)
        sel_type = self._resolve_type(selected, selection_type)
        prompt = self._build_analysis_prompt(
            selected, lang_name, sentence_context, paragraph_context, sel_type
        )
        messages = [
            {"role": "system", "content": self._analysis_system_prompt()},
            {"role": "user", "content": prompt},
        ]
        client = get_llm_client()
        try:
            yield from client.generate_stream(messages, temperature=0.4)
        except Exception:
            logger.exception(f"划词流式分析异常 selected={selected!r}")
            yield "[错误] 分析中断，请重试"

    # ------------------------------------------------------------------
    # 私有工具方法
    # ------------------------------------------------------------------

    @staticmethod
    def _inject_context(message: str, doc_context: Optional[str]) -> str:
        """将文档上下文注入用户消息"""
        if not doc_context:
            return message
        return f"【当前阅读上下文】\n{doc_context[:500]}\n\n" f"【用户提问】\n{message}"

    @staticmethod
    def _resolve_type(selected: str, selection_type: str) -> str:
        if selection_type != "auto":
            return selection_type
        return "sentence" if len(selected.split()) > 3 else "word"

    @staticmethod
    def _analysis_system_prompt() -> str:
        return (
            "你是专业的外语学习助手，用中文回答，语言简洁清晰，"
            "适合语言学习者阅读。重点结合上下文解释，不要孤立分析。"
        )

    @staticmethod
    def _build_system_prompt(language: str) -> str:
        lang_name = LANG_NAMES.get(language, language)
        return (
            f"你是一位专业的{lang_name}学习助手。"
            f"用户正在学习{lang_name}，你需要用清晰的中文帮助他们理解语言知识。\n"
            "你可以解答词汇、语法、发音、文化背景等问题。\n"
            "回答要简洁实用，多举例子，避免过度学术化。\n"
            "如果用户用中文提问，用中文回答；如果用目标语言提问，先用目标语言回答再加中文解释。"
        )

    @staticmethod
    def _build_analysis_prompt(
        selected: str, lang_name: str, sentence_ctx: str, para_ctx: str, sel_type: str
    ) -> str:
        ctx_section = ""
        if para_ctx and para_ctx.strip() != selected.strip():
            ctx_section += f"\n**所在段落**：\n> {para_ctx[:400]}\n"
        if sentence_ctx and sentence_ctx.strip() != selected.strip():
            ctx_section += f"\n**所在句子**：\n> {sentence_ctx}\n"

        if sel_type == "word":
            return f"""用户正在阅读{lang_name}材料，选中了这个词：

**选中词**：{selected}
{ctx_section}
请结合上下文，用中文分析（格式清晰，用 markdown）：

1. **在本句中的含义**（结合语境，不要只给词典释义）
2. **词性 & 基本释义**（列出 1-2 个核心义项）
3. **搭配 & 用法**（2-3 个常见搭配或固定表达）
4. **记忆提示**（词根/联想/对比易混词，任选一种）"""

        else:
            return f"""用户正在阅读{lang_name}材料，选中了这段文字：

**选中内容**：
> {selected}
{ctx_section}
请结合上下文，用中文分析（格式清晰，用 markdown）：

1. **整体含义**（自然流畅的中文翻译）
2. **语法结构**（标注主干，指出关键语法点）
3. **重点词汇/表达**（2-3 个值得学习的词或短语，说明语境含义）
4. **延伸**（相关表达或同义改写，可选）"""


# ------------------------------------------------------------------
# 全局单例
# ------------------------------------------------------------------

_chat_service: Optional[ChatService] = None
_chat_service_lock = threading.Lock()


def get_chat_service() -> ChatService:
    global _chat_service
    if _chat_service is None:
        with _chat_service_lock:
            if _chat_service is None:
                try:
                    _chat_service = ChatService()
                except Exception:
                    logger.exception("ChatService 初始化失败")
                    raise
    return _chat_service
