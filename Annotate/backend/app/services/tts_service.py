# services/tts_service.py
"""
Edge TTS 语音合成服务（按句缓存）
"""
import asyncio
import hashlib
import os
from typing import Optional

import edge_tts

from ..utils.logger import get_logger

logger = get_logger(__name__)

# 音频缓存目录
CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "tts_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# 语言 → 默认 voice 映射
VOICE_MAP = {
    "es": "es-ES-AlvaroNeural",
    "fr": "fr-FR-HenriNeural",
    "de": "de-DE-ConradNeural",
    "it": "it-IT-DiegoNeural",
    "en": "en-US-GuyNeural",
    "pt": "pt-BR-AntonioNeural",
    "ru": "ru-RU-DmitryNeural",
    "ja": "ja-JP-KeitaNeural",
    "ko": "ko-KR-InJoonNeural",
    "zh": "zh-CN-YunxiNeural",
}

# 语言名称 → 语言代码
LANG_NAME_MAP = {
    "spanish": "es", "español": "es",
    "french": "fr", "français": "fr",
    "german": "de", "deutsch": "de",
    "italian": "it", "italiano": "it",
    "english": "en",
    "portuguese": "pt",
    "russian": "ru",
    "japanese": "ja",
    "korean": "ko",
    "chinese": "zh",
}


def _resolve_voice(language: str, voice: Optional[str] = None) -> str:
    """根据语言获取 voice，支持自定义覆盖"""
    if voice:
        return voice
    lang_code = LANG_NAME_MAP.get(language.lower(), language.lower())
    return VOICE_MAP.get(lang_code, "es-ES-AlvaroNeural")


def _cache_key(text: str, voice: str) -> str:
    """生成缓存文件名"""
    h = hashlib.md5(f"{voice}:{text}".encode("utf-8")).hexdigest()
    return os.path.join(CACHE_DIR, f"{h}.mp3")


async def _generate_async(text: str, voice: str, output_path: str):
    """异步生成音频"""
    tts = edge_tts.Communicate(text=text, voice=voice)
    await tts.save(output_path)


def generate_tts(text: str, language: str = "es", voice: Optional[str] = None) -> Optional[str]:
    """
    生成 TTS 音频，返回缓存文件路径。

    Args:
        text: 要合成的文本
        language: 语言代码或名称
        voice: 指定 voice（可选，不传则按语言自动选择）

    Returns:
        mp3 文件路径，失败返回 None
    """
    if not text or not text.strip():
        return None

    resolved_voice = _resolve_voice(language, voice)
    cache_path = _cache_key(text, resolved_voice)

    # 命中缓存直接返回
    if os.path.exists(cache_path):
        logger.info(f"TTS 缓存命中: {cache_path}")
        return cache_path

    try:
        logger.info(f"TTS 生成: voice={resolved_voice}, text={text[:50]}...")
        asyncio.run(_generate_async(text, resolved_voice, cache_path))
        logger.info(f"TTS 生成成功: {cache_path}")
        return cache_path
    except Exception as e:
        logger.error(f"TTS 生成失败: {e}")
        # 清理可能的不完整文件
        if os.path.exists(cache_path):
            os.remove(cache_path)
        return None


def get_supported_voices():
    """返回支持的语言和默认 voice 列表"""
    return [
        {"lang": code, "voice": voice, "name": name}
        for name, code in LANG_NAME_MAP.items()
        if (voice := VOICE_MAP.get(code))
    ]
