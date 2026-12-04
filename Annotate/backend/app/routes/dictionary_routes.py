# routes/dictionary_routes.py
"""
词典查询 API 路由

接口列表：
  POST /api/dict/lookup       单词查询（本地优先，自动 LLM 兜底）
  POST /api/dict/deep         深度解析（强制 LLM）
  GET  /api/dict/languages    支持的语言列表
  GET  /api/dict/stats        词库统计
  POST /api/dict/reload       热重载词库（管理用）
"""
import time
from flask import Blueprint, request, jsonify
from ..services.dictionary import DictionaryService
from ..utils.logger import get_logger

logger = get_logger(__name__)
bp = Blueprint("dictionary", __name__, url_prefix="/api/dict")

# 单例词典服务
_dict_service: DictionaryService = None


def get_dict_service() -> DictionaryService:
    global _dict_service
    if _dict_service is None:
        _dict_service = DictionaryService()
    return _dict_service


# ------------------------------------------------------------------
# 单词查询
# ------------------------------------------------------------------

@bp.route("/lookup", methods=["POST"])
def lookup():
    """
    单词查询。本地词库优先，找不到自动调 LLM 补充。

    请求体：
        {
            "word":     "hola",          // 必填，查询的词
            "language": "es",            // 必填，语言代码 es/fr/ru
            "lemma":    "hola"           // 可选，词根原形（提高命中率）
        }

    返回：
        {
            "word": "hola",
            "language": "es",
            "definitions": [...],        // 词典条目列表
            "source": "local" | "llm",   // 数据来源
            "found": true,
            "_ms": 12                    // 耗时(ms)
        }
    """
    start = time.time()
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "请提供 JSON 请求体"}), 400

    word = (data.get("word") or "").strip()
    language = (data.get("language") or "").strip().lower()
    lemma = (data.get("lemma") or "").strip() or None

    if not word:
        return jsonify({"error": "缺少参数: word"}), 400
    if not language:
        return jsonify({"error": "缺少参数: language"}), 400
    if language not in {"en", "es", "fr", "ru"}:
        return jsonify({"error": f"不支持的语言: {language}，支持 en/es/fr/ru"}), 400

    svc = get_dict_service()

    # 先查本地，判断来源
    local_result = svc.lookup_local_only(word, language, lemma)
    if local_result:
        source = "local"
        definitions = local_result
    else:
        # 本地没有，触发 LLM
        definitions = svc.lookup(word, language, lemma)
        source = "llm" if definitions else "not_found"

    elapsed = int((time.time() - start) * 1000)
    return jsonify({
        "word": word,
        "language": language,
        "definitions": definitions,
        "found": bool(definitions),
        "source": source,
        "_ms": elapsed,
    })


# ------------------------------------------------------------------
# 深度解析
# ------------------------------------------------------------------

@bp.route("/deep", methods=["POST"])
def deep():
    """
    深度解析：强制调用 LLM，返回结构化详细信息。

    请求体：
        {
            "word":     "hablar",        // 必填
            "language": "es",            // 必填
            "context":  "Ella habla...", // 可选，上下文句子
            "pos":      "VERB"           // 可选，词性
        }

    返回：LLM 结构化分析结果（pronunciation/definitions/collocations/notes）
    """
    start = time.time()
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "请提供 JSON 请求体"}), 400

    word = (data.get("word") or "").strip()
    language = (data.get("language") or "").strip().lower()
    context = (data.get("context") or "").strip()
    pos = (data.get("pos") or "").strip().upper()

    if not word:
        return jsonify({"error": "缺少参数: word"}), 400
    if not language:
        return jsonify({"error": "缺少参数: language"}), 400
    if language not in {"en", "es", "fr", "ru"}:
        return jsonify({"error": f"不支持的语言: {language}"}), 400

    svc = get_dict_service()
    try:
        result = svc.deep_analyze(word, language, context, pos)
        result["_ms"] = int((time.time() - start) * 1000)
        return jsonify(result)
    except Exception as e:
        logger.error(f"深度解析失败 [{word}/{language}]: {e}")
        return jsonify({"error": "深度解析失败，请稍后再试"}), 500


# ------------------------------------------------------------------
# 支持的语言
# ------------------------------------------------------------------

@bp.route("/languages", methods=["GET"])
def languages():
    """返回支持的语言列表"""
    return jsonify({
        "supported": [
            {"code": "en", "name": "英语"},
            {"code": "es", "name": "西班牙语"},
            {"code": "fr", "name": "法语"},
            {"code": "ru", "name": "俄语"},
        ],
        "default": "en",
    })


# ------------------------------------------------------------------
# 词库统计
# ------------------------------------------------------------------

@bp.route("/stats", methods=["GET"])
def stats():
    """返回各语言词库词条数量"""
    svc = get_dict_service()
    return jsonify({
        "dict_path": svc.dict_path,
        "counts": svc.stats(),
    })


# ------------------------------------------------------------------
# 热重载（管理接口）
# ------------------------------------------------------------------

@bp.route("/reload", methods=["POST"])
def reload_dict():
    """
    热重载词库，无需重启服务。

    请求体（可选）：
        {"language": "es"}   // 不传则重载全部
    """
    data = request.get_json(silent=True) or {}
    lang = data.get("language")

    svc = get_dict_service()
    svc.reload(lang)
    return jsonify({
        "message": f"词库已重载: {lang or '全部'}",
        "counts": svc.stats(),
    })
