from flask import Blueprint, request, jsonify, send_file

from ..services.tts_service import generate_tts, get_supported_voices

bp = Blueprint("tts", __name__)


@bp.route("/tts", methods=["POST"])
def tts():
    """
    文本转语音接口

    请求 JSON:
        text: 要合成的文本（必填）
        language: 语言代码或名称，默认 "es"
        voice: 指定 voice（可选）

    返回: audio/mpeg 音频流
    """
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    language = (data.get("language") or "es").strip()
    voice = (data.get("voice") or "").strip() or None

    if not text:
        return jsonify({"detail": "text 参数不能为空"}), 400

    file_path = generate_tts(text, language=language, voice=voice)

    if not file_path:
        return jsonify({"detail": "语音合成失败，请稍后重试"}), 500

    return send_file(file_path, mimetype="audio/mpeg")


@bp.route("/tts/voices", methods=["GET"])
def voices():
    """返回支持的语言和默认 voice 列表"""
    return jsonify(get_supported_voices())
