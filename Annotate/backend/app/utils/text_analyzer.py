import spacy
from typing import List, Dict, Optional
from .logger import get_logger

logger = get_logger(__name__)

# 模型缓存，避免重复加载
_spacy_models = {}

# 语言到模型名的映射
MODEL_MAP = {
    "spanish": "es_core_news_sm",
    "es": "es_core_news_sm",
    "french": "fr_core_news_sm",
    "fr": "fr_core_news_sm",
    "german": "de_core_news_sm",
    "de": "de_core_news_sm",
    "italian": "it_core_news_sm",
    "it": "it_core_news_sm",
    "english": "en_core_web_sm",
    "en": "en_core_web_sm",
    # 默认用西语
    "default": "es_core_news_sm",
}


def get_spacy_model(language: str = "spanish"):
    """
    根据语言加载对应的 spaCy 模型
    模型会缓存，第二次调用不重复加载
    """
    # 转成小写
    lang = language.lower()

    # 获取模型名，没有就用默认
    model_name = MODEL_MAP.get(lang, MODEL_MAP["default"])

    # 如果已经加载过，直接返回缓存
    if model_name in _spacy_models:
        return _spacy_models[model_name]

    # 第一次加载
    try:
        logger.info(f"加载 spaCy 模型: {model_name}")
        nlp = spacy.load(model_name)
        _spacy_models[model_name] = nlp
        return nlp
    except OSError as e:
        logger.error(f"加载模型失败 {model_name}: {e}")
        logger.info("尝试加载默认西语模型")

        # 如果指定的模型没有，用西语兜底
        try:
            nlp = spacy.load(MODEL_MAP["default"])
            _spacy_models[MODEL_MAP["default"]] = nlp
            return nlp
        except:
            logger.error(
                "连默认模型都加载失败，请安装: python -m spacy download es_core_news_sm"
            )
            return None


def analyze_text(text: str, block_id: int, language: str = "spanish") -> List[Dict]:
    """
    分析文本，返回句子和token信息

    Args:
        text: 要分析的文本
        block_id: 段落ID
        language: 语言

    Returns:
        句子列表，每个句子包含tokens
    """
    # 1. 获取模型
    nlp = get_spacy_model(language)

    # 2. 如果模型都没加载成功，返回空列表
    if nlp is None:
        logger.error(f"无法加载语言模型: {language}，返回空结果")
        return []

    # 3. 处理文本
    try:
        doc = nlp(text)
    except Exception as e:
        logger.error(f"spaCy 处理失败: {e}")
        return []

    sentences = []

    # 4. 遍历句子
    for sent_id, sent in enumerate(doc.sents):
        tokens = []

        # 遍历句子里的每个词
        for token_id, token in enumerate(sent):
            token_info = {
                "token_id": f"b{block_id}_s{sent_id}_t{token_id}",
                "text": token.text,
                "lemma": token.lemma_,
                "pos": token.pos_,
                "tag": token.tag_,
                "morph": str(token.morph) if token.morph else "",
                "dep": token.dep_,
                "head": token.head.i - token.i,
                "start_char": token.idx,
                "end_char": token.idx + len(token.text),
            }
            tokens.append(token_info)

        # 句子信息
        sentence_info = {
            "sentence_id": f"b{block_id}_s{sent_id}",
            "text": sent.text,
            "start_char": sent.start_char,
            "end_char": sent.end_char,
            "tokens": tokens,
        }
        sentences.append(sentence_info)

    return sentences


def get_supported_languages() -> List[str]:
    """返回支持的语言列表"""
    return list(set([k for k in MODEL_MAP.keys() if len(k) == 2]))  # 返回语言代码
