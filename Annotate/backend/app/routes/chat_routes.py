# routes/chat_routes.py
"""
对话 & 划词分析 & 收藏 API

接口列表：
  POST  /api/chat/send              自由对话（SSE 流式）
  POST  /api/chat/send/sync         自由对话（同步，用于调试）
  POST  /api/chat/analyze           划词/划句分析（SSE 流式）
  GET   /api/chat/history/<sid>     获取会话历史
  DELETE /api/chat/session/<sid>    清空会话

  POST  /api/chat/bookmark          收藏生词或句子
  GET   /api/chat/bookmark          获取收藏列表
  DELETE /api/chat/bookmark/<id>    删除收藏
  PUT   /api/chat/bookmark/<id>/note 更新笔记
"""
import json
import time
import uuid
from flask import Blueprint, request, jsonify, Response, stream_with_context

from ..services.chat_service import get_chat_service
from ..extension import db
from ..models.bookmark import Bookmark
from ..utils.logger import get_logger

logger = get_logger(__name__)
bp = Blueprint("chat", __name__, url_prefix="/api/chat")


# ====================================================================
# 工具函数
# ====================================================================

def _sse(data: dict) -> str:
    """格式化为 SSE 事件字符串"""
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


def _require_json():
    data = request.get_json(silent=True) or {}
    return data


# ====================================================================
# 自由对话
# ====================================================================

@bp.route("/send", methods=["POST"])
def send_message():
    """
    与 LLM 自由对话（SSE 流式输出）。

    请求体：
        {
            "session_id":   "uuid",      // 会话 ID，不传则自动生成
            "message":      "你好",       // 用户消息（必填）
            "language":     "en",        // 正在学习的语言（默认 en）
            "doc_context":  "..."        // 当前阅读的文档片段（可选）
        }

    响应：text/event-stream
        data: {"type": "delta", "content": "你"}
        data: {"type": "delta", "content": "好"}
        data: {"type": "done",  "session_id": "..."}
    """
    data = _require_json()
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "message 不能为空"}), 400

    session_id  = (data.get("session_id") or uuid.uuid4().hex)
    language    = (data.get("language") or "en").lower().strip()
    doc_context = data.get("doc_context") or ""

    svc = get_chat_service()

    def generate():
        try:
            # 立即发一帧 ping，让小程序的 onChunkReceived 来得及注册
            yield _sse({"type": "ping"})
            for chunk in svc.chat_stream(session_id, message, language, doc_context):
                yield _sse({"type": "delta", "content": chunk})
            yield _sse({"type": "done", "session_id": session_id})
        except Exception as e:
            logger.error(f"流式对话异常: {e}")
            yield _sse({"type": "error", "message": str(e)})

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
        },
    )


@bp.route("/send/sync", methods=["POST"])
def send_message_sync():
    """
    自由对话（同步版，一次性返回完整回复）。

    请求/响应同 /send，但响应为普通 JSON：
        {"reply": "...", "session_id": "..."}
    """
    data = _require_json()
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "message 不能为空"}), 400

    session_id  = (data.get("session_id") or uuid.uuid4().hex)
    language    = (data.get("language") or "en").lower().strip()
    doc_context = data.get("doc_context") or ""

    svc = get_chat_service()
    reply = svc.chat_sync(session_id, message, language, doc_context)
    return jsonify({"reply": reply, "session_id": session_id})


# ====================================================================
# 划词/划句分析
# ====================================================================

@bp.route("/analyze", methods=["POST"])
def analyze_selection():
    """
    用户在阅读材料中划取词或句子，结合上下文分析（SSE 流式）。

    请求体：
        {
            "selected":   "abandon",        // 选中的词或句子（必填）
            "language":   "en",             // 材料语言（必填）
            "sentence":   "He abandoned..", // 选中内容所在完整句子（强烈建议传）
            "paragraph":  "...",            // 所在段落（可选，更完整的上下文）
            "type":       "auto"            // "word"/"sentence"/"auto"
        }

    响应：text/event-stream（同 /send）
    """
    data = _require_json()
    selected = (data.get("selected") or "").strip()
    if not selected:
        return jsonify({"error": "selected 不能为空"}), 400

    language   = (data.get("language") or "en").lower().strip()
    sentence   = (data.get("sentence") or "").strip()
    paragraph  = (data.get("paragraph") or "").strip()
    sel_type   = (data.get("type") or "auto").lower().strip()

    svc = get_chat_service()

    def generate():
        try:
            yield _sse({"type": "ping"})
            for chunk in svc.analyze_selection_stream(
                selected, language, sentence, paragraph, sel_type
            ):
                yield _sse({"type": "delta", "content": chunk})
            yield _sse({"type": "done"})
        except Exception as e:
            logger.error(f"划词分析异常: {e}")
            yield _sse({"type": "error", "message": str(e)})

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
        },
    )


@bp.route("/analyze/sync", methods=["POST"])
def analyze_selection_sync():
    """
    划词分析（同步版）。响应：{"analysis": "..."}
    """
    data = _require_json()
    selected = (data.get("selected") or "").strip()
    if not selected:
        return jsonify({"error": "selected 不能为空"}), 400

    language  = (data.get("language") or "en").lower().strip()
    sentence  = (data.get("sentence") or "").strip()
    paragraph = (data.get("paragraph") or "").strip()
    sel_type  = (data.get("type") or "auto").lower().strip()

    svc = get_chat_service()
    result = svc.analyze_selection(selected, language, sentence, paragraph, sel_type)
    return jsonify({"analysis": result})


# ====================================================================
# 会话历史
# ====================================================================

@bp.route("/history/<session_id>", methods=["GET"])
def get_history(session_id: str):
    """返回会话历史（不含 system 消息）"""
    svc = get_chat_service()
    history = svc.get_history(session_id)
    return jsonify({"session_id": session_id, "history": history})


@bp.route("/session/<session_id>", methods=["DELETE"])
def clear_session(session_id: str):
    """清空并删除会话"""
    svc = get_chat_service()
    svc.clear_session(session_id)
    return jsonify({"message": f"会话 {session_id} 已清空"})


# ====================================================================
# 收藏 — 生词 / 句子
# ====================================================================

@bp.route("/bookmark", methods=["POST"])
def add_bookmark():
    """
    收藏生词或句子。

    请求体：
        {
            "user_id":   "test_user",
            "content":   "abandon",         // 词或句子（必填）
            "item_type": "word",            // "word" 或 "sentence"
            "sentence":  "He abandoned...", // 所在句子（可选）
            "paragraph": "...",             // 所在段落（可选）
            "language":  "en",
            "doc_id":    1,                 // 关联文档（可选）
            "note":      "我的笔记"          // 用户笔记（可选）
        }

    响应：{"id": 1, "message": "收藏成功"}
    """
    data = _require_json()
    content  = (data.get("content") or "").strip()
    user_id  = (data.get("user_id") or "test_user").strip()
    if not content:
        return jsonify({"error": "content 不能为空"}), 400

    # 检查是否已收藏（同一用户同一内容同一语言）
    existing = Bookmark.query.filter_by(
        user_id=user_id,
        content=content,
        language=data.get("language", "en"),
    ).first()
    if existing:
        return jsonify({"id": existing.id, "message": "已在收藏中"}), 200

    bm = Bookmark(
        user_id   = user_id,
        item_type = data.get("item_type", "word"),
        content   = content,
        sentence  = data.get("sentence", ""),
        paragraph = data.get("paragraph", ""),
        language  = data.get("language", "en"),
        doc_id    = data.get("doc_id"),
        note      = data.get("note", ""),
        create_time = time.time(),
    )
    db.session.add(bm)
    try:
        db.session.commit()
        return jsonify({"id": bm.id, "message": "收藏成功"}), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"收藏失败: {e}")
        return jsonify({"error": "收藏失败"}), 500


@bp.route("/bookmark", methods=["GET"])
def list_bookmarks():
    """
    获取收藏列表。

    查询参数：
        user_id    用户 ID（默认 test_user）
        language   按语言筛选（可选）
        item_type  按类型筛选 word/sentence（可选）
        page       页码（默认 1）
        per_page   每页数量（默认 20）
    """
    user_id   = request.args.get("user_id", "test_user")
    language  = request.args.get("language")
    item_type = request.args.get("item_type")
    page      = request.args.get("page", 1, type=int) or 1
    per_page  = min(request.args.get("per_page", 20, type=int) or 20, 100)

    q = Bookmark.query.filter_by(user_id=user_id)
    if language:
        q = q.filter_by(language=language)
    if item_type:
        q = q.filter_by(item_type=item_type)

    q = q.order_by(Bookmark.create_time.desc())
    total = q.count()
    items = q.offset((page - 1) * per_page).limit(per_page).all()

    return jsonify({
        "total":    total,
        "page":     page,
        "per_page": per_page,
        "items":    [bm.to_dict() for bm in items],
    })


@bp.route("/bookmark/<int:bm_id>", methods=["DELETE"])
def delete_bookmark(bm_id: int):
    """删除收藏"""
    user_id = request.args.get("user_id", "test_user")
    bm = Bookmark.query.filter_by(id=bm_id, user_id=user_id).first()
    if not bm:
        return jsonify({"error": "收藏不存在"}), 404
    db.session.delete(bm)
    db.session.commit()
    return jsonify({"message": "已删除"})


@bp.route("/bookmark/<int:bm_id>/note", methods=["PUT"])
def update_note(bm_id: int):
    """
    更新收藏的笔记或分析内容。

    请求体：
        {
            "user_id": "test_user",
            "note":     "我的笔记",       // 可选
            "analysis": "LLM 分析结果"   // 可选，首次分析后填入
        }
    """
    data = _require_json()
    user_id = (data.get("user_id") or "test_user").strip()
    bm = Bookmark.query.filter_by(id=bm_id, user_id=user_id).first()
    if not bm:
        return jsonify({"error": "收藏不存在"}), 404

    if "note" in data:
        bm.note = data["note"]
    if "analysis" in data:
        bm.analysis = data["analysis"]

    db.session.commit()
    return jsonify(bm.to_dict())
