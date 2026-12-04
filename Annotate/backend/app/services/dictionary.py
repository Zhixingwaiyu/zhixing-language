# services/dictionary.py
"""
词典服务：FreeDict 本地词库优先，查不到自动用 LLM 补充。
支持西班牙语(es)、法语(fr)、俄语(ru)。
"""
import json
import os
import re
import time
import logging
import threading
from typing import List, Dict, Optional

logger = logging.getLogger(__name__) 

# LLM 查询结果内存缓存（进程级，重启后失效）
_llm_cache: Dict[str, Dict] = {}

# LLM 限流：每个词每分钟最多查 2 次
_llm_call_log: Dict[str, List[float]] = {}

# 缓存/限流操作的锁
_llm_cache_lock = threading.Lock()


class DictionaryService:
    """
    词典服务。

    查询优先级：
    1. 本地 JSON 词库（精确匹配）
    2. 本地 JSON 词库（原形 lemma 匹配）
    3. LLM 补充（仅当本地完全找不到时）
    """

    SUPPORTED_LANGS = {"en", "es", "fr", "ru"}

    # 语言名称到代码的映射
    LANG_NAME_MAP = {
        'spanish': 'es', 'español': 'es', 'es': 'es',
        'french': 'fr', 'français': 'fr', 'fr': 'fr',
        'russian': 'ru', 'русский': 'ru', 'ru': 'ru',
        'english': 'en', 'en': 'en',
        'german': 'de', 'deutsch': 'de', 'de': 'de',
        'italian': 'it', 'italiano': 'it', 'it': 'it',
    }

    def __init__(self, dict_path: Optional[str] = None):
        if dict_path is None:
            # 默认在项目根的 config/dictionaries
            base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            dict_path = os.path.join(base, "config", "dictionaries")

        self.dict_path = dict_path
        self.dictionaries: Dict[str, Dict] = {}
        os.makedirs(dict_path, exist_ok=True)
        self._load_all()

    # ------------------------------------------------------------------
    # 语言代码转换
    # ------------------------------------------------------------------

    def _get_lang_code(self, language: str) -> str:
        """将语言名称转换为代码"""
        lang = language.lower().strip()
        return self.LANG_NAME_MAP.get(lang, 'en')

    # ------------------------------------------------------------------
    # 加载
    # ------------------------------------------------------------------

    def _load_all(self):
        for lang in self.SUPPORTED_LANGS:
            filepath = os.path.join(self.dict_path, f"{lang}.json")
            if os.path.exists(filepath):
                self._load_file(lang, filepath)
            else:
                logger.info(f"词库文件不存在，跳过: {filepath}")
                self.dictionaries[lang] = {}

    def _load_file(self, lang: str, filepath: str):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.dictionaries[lang] = data
            logger.info(f"加载词库 {lang}: {len(data)} 词条")
        except json.JSONDecodeError:
            logger.warning(f"词库文件损坏: {filepath}")
            self.dictionaries[lang] = {}
        except Exception as e:
            logger.warning(f"加载词库失败 {filepath}: {e}")
            self.dictionaries[lang] = {}

    def reload(self, lang: Optional[str] = None):
        """热重载词库（不重启服务）"""
        langs = [lang] if lang else list(self.SUPPORTED_LANGS)
        for l in langs:
            filepath = os.path.join(self.dict_path, f"{l}.json")
            if os.path.exists(filepath):
                self._load_file(l, filepath)

    # ------------------------------------------------------------------
    # 核心查询
    # ------------------------------------------------------------------

    def lookup(self, word: str, language: str,
               lemma: Optional[str] = None) -> List[Dict]:
        """
        查询单词释义。

        Args:
            word: 原始词形（可能是变形）
            language: 语言代码或名称 (es/spanish, fr/french, ru/russian)
            lemma: 原形（可选），用于本地找不到时回退查询

        Returns:
            词典条目列表，每项包含 pos/definition/example 字段。
            空列表表示未找到。
        """
        if not word or not isinstance(word, str):
            return []

        # 转换语言代码
        lang = self._get_lang_code(language)
        if lang not in self.SUPPORTED_LANGS:
            logger.warning(f"不支持的语言: {language} -> {lang}")
            return []

        word_norm = word.lower().strip()
        lemma_norm = lemma.lower().strip() if lemma else word_norm

        # 1. 精确匹配
        result = self._local_lookup(word_norm, lang)
        if result:
            return result

        # 2. 原形匹配（词形还原后的词根）
        if lemma_norm and lemma_norm != word_norm:
            result = self._local_lookup(lemma_norm, lang)
            if result:
                return result

        # 3. LLM 补充
        return self._llm_lookup(word_norm, lang, lemma_norm)

    def lookup_local_only(self, word: str, language: str,
                          lemma: Optional[str] = None) -> List[Dict]:
        """仅查本地词库，不触发 LLM（用于批量/快速场景）"""
        if not word:
            return []
        lang = self._get_lang_code(language)
        word_norm = word.lower().strip()
        result = self._local_lookup(word_norm, lang)
        if result:
            return result
        if lemma:
            result = self._local_lookup(lemma.lower().strip(), lang)
        return result or []

    def deep_analyze(self, word: str, language: str,
                     context: str = "", pos: str = "") -> Dict:
        """
        深度解析：强制调用 LLM，返回结构化信息。

        Args:
            word: 单词
            language: 语言代码
            context: 上下文句子
            pos: 词性（VERB/NOUN/ADJ 等）

        Returns:
            {explanation, examples, collocations, source}
        """
        from .llm_client import get_llm_client

        lang_code = self._get_lang_code(language)
        lang_name = {"en": "英语", "es": "西班牙语", "fr": "法语", "ru": "俄语"}.get(lang_code, language)

        system = (
            "你是专业的多语言词典助手，请用中文回答，输出严格的 JSON 格式，"
            "不要有任何多余的文字。"
        )
        prompt = f"""请对以下单词做深度解析，输出 JSON：

单词：{word}
语言：{lang_name}
词性：{pos or "未知"}
上下文：{context or "无"}

输出格式（JSON）：
{{
  "word": "{word}",
  "pronunciation": "国际音标（若有）",
  "pos": "词性",
  "definitions": [
    {{"meaning": "释义1", "example": "例句（原文）", "example_zh": "例句（中文）"}},
    {{"meaning": "释义2", "example": "例句（原文）", "example_zh": "例句（中文）"}}
  ],
  "collocations": ["常见搭配1", "常见搭配2", "常见搭配3"],
  "notes": "用法说明（可选）"
}}"""

        client = get_llm_client()
        raw = client.generate(prompt, system_prompt=system, temperature=0.3)
        if not raw:
            return {"error": "LLM 无响应", "source": "llm"}

        parsed = self._parse_json_response(raw)
        parsed["source"] = "llm_deep"
        return parsed

    # ------------------------------------------------------------------
    # 内部方法
    # ------------------------------------------------------------------

    def _local_lookup(self, word: str, lang: str) -> List[Dict]:
        data = self.dictionaries.get(lang, {})
        result = data.get(word, [])
        if isinstance(result, list):
            return result
        if isinstance(result, dict):
            return [result]
        return []

    def _llm_lookup(self, word: str, lang: str, lemma: str) -> List[Dict]:
        """调用 LLM 查询，带限流和缓存"""
        cache_key = f"{lang}:{word}"

        with _llm_cache_lock:
            # 内存缓存命中
            if cache_key in _llm_cache:
                logger.debug(f"LLM 缓存命中: {cache_key}")
                return _llm_cache[cache_key]

            # 限流
            now = time.time()
            calls = [t for t in _llm_call_log.get(cache_key, []) if now - t < 60]
            if len(calls) >= 2:
                logger.warning(f"LLM 限流: {cache_key}")
                return []
            calls.append(now)
            _llm_call_log[cache_key] = calls

        try:
            from .llm_client import get_llm_client
            client = get_llm_client()
        except Exception as e:
            logger.error(f"获取 LLM 客户端失败: {e}")
            return []

        lang_name = {"en": "英语", "es": "西班牙语", "fr": "法语", "ru": "俄语"}.get(lang, lang)
        lookup_word = lemma if lemma and lemma != word else word

        system = "你是专业的多语言词典助手，只输出 JSON，不要额外文字。"
        prompt = f"""查询{lang_name}单词，输出 JSON：

单词：{lookup_word}

格式：
[
  {{"pos": "词性（中文）", "definition": "中文释义", "example": "例句（原文）"}}
]

只输出 JSON 数组，最多 3 条。"""

        raw = client.generate(prompt, system_prompt=system, temperature=0.2)
        if not raw:
            return []

        result = self._parse_json_response(raw)
        if isinstance(result, list) and result:
            with _llm_cache_lock:
                _llm_cache[cache_key] = result
            logger.info(f"LLM 补充词条: {cache_key} -> {len(result)} 条")
            return result

        return []

    @staticmethod
    def _parse_json_response(raw: str) -> any:
        """从 LLM 输出中提取 JSON"""
        raw = raw.strip()
        # 去掉 markdown 代码块
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        raw = raw.strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # 尝试提取第一个 JSON 数组或对象
            m = re.search(r"(\[.*?\]|\{.*?\})", raw, re.DOTALL)
            if m:
                try:
                    return json.loads(m.group(1))
                except Exception:
                    pass
            logger.warning(f"无法解析 LLM JSON: {raw[:100]}")
            return {}

    # ------------------------------------------------------------------
    # 统计
    # ------------------------------------------------------------------

    def stats(self) -> Dict:
        """返回各语言词库大小"""
        return {lang: len(data) for lang, data in self.dictionaries.items()}