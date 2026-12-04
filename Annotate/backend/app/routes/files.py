from flask import Blueprint, request, jsonify, current_app, g
from werkzeug.utils import secure_filename
from ..utils.jwt_helper import require_auth

from ..utils.text_cleaner import (
    clean_text,
    pdf_to_page_images,
    image_file_to_bytes,
    fetch_and_extract_text_from_url,
)
from ..services.study_generator import generate_study_materials

from ..extension import db
from ..models.database_model import Document

import os
import uuid
from ..config import Config
import time

from ..utils.logger import get_logger

logger = get_logger(__name__)

bp = Blueprint("files", __name__)

# 语言标准化映射（统一存储为小写）
LANG_STANDARD_MAP = {
    'en': 'english', 'english': 'english', 'English': 'english',
    'es': 'spanish', 'spanish': 'spanish', 'Spanish': 'spanish',
    'fr': 'french', 'french': 'french', 'French': 'french',
    'ru': 'russian', 'russian': 'russian', 'Russian': 'russian',
}


def normalize_language(raw_lang: str) -> str:
    """标准化语言名称，返回小写标准值，默认返回 'spanish'"""
    if not raw_lang:
        return 'spanish'
    lower_lang = raw_lang.strip().lower()
    # 直接映射
    if lower_lang in LANG_STANDARD_MAP:
        return LANG_STANDARD_MAP[lower_lang]
    # 处理短代码
    if lower_lang in ['en', 'es', 'fr', 'ru']:
        return LANG_STANDARD_MAP[lower_lang]
    return 'spanish'


@bp.route("/upload", methods=["POST"])
@require_auth
def upload_text():
    """
    接收材料（文件、文本或 URL），提取文字并生成学习资料。
    PDF / 图片 → 转为页面图片 → 视觉模型 OCR + 清洗
    文本 / URL → 直接进入 spaCy 分析
    """
    # 获取参数并标准化语言
    raw_lang = request.form.get("target_language", "").strip() or "Spanish"
    target_language = normalize_language(raw_lang)
    logger.info(f"标准化语言: {raw_lang} -> {target_language}")

    level = request.form.get("level", "").strip().lower() or "beginner"
    purpose = request.form.get("purpose", "").strip() or None

    raw_text_input = request.form.get("raw_text", "") or ""
    url_input = request.form.get("url", "") or ""

    user_id = str(g.user_id)
    title = request.form.get("title", "Untitled")

    page_images = []  # 页面图片，供视觉模型 OCR + 清洗
    extracted_text = ""  # 仅 raw_text / URL 场景使用
    filename = None
    source_type = None

    # 1. 文件上传：转为图片，交给视觉模型处理
    if "file" in request.files and request.files["file"].filename:
        file = request.files["file"]
        filename = secure_filename(file.filename)
        lower_name = filename.lower()
        source_type = "file"

        try:
            if lower_name.endswith(".pdf"):
                page_images = pdf_to_page_images(file)
            elif lower_name.endswith((".jpg", ".jpeg", ".png")):
                page_images = [image_file_to_bytes(file)]
            elif lower_name.endswith((".txt", ".md", ".csv")):
                # 纯文本文件不需要视觉模型
                content_bytes = file.read()
                extracted_text = content_bytes.decode("utf-8", errors="ignore")
            else:
                return (
                    jsonify(
                        {
                            "detail": "不支持的文件类型，目前支持：.txt/.md/.csv/.pdf/.jpg/.jpeg/.png"
                        }
                    ),
                    400,
                )
        except Exception as exc:
            logger.error(f"文件解析失败: {exc}")
            return (
                jsonify({"detail": f"文件解析失败：{str(exc) or '未知错误'}"}),
                500,
            )

    # 2. 纯文本输入
    elif raw_text_input.strip():
        extracted_text = raw_text_input
        source_type = "raw_text"

    # 3. URL 输入
    elif url_input.strip():
        try:
            extracted_text = fetch_and_extract_text_from_url(url_input.strip())
            filename = url_input.strip()
            source_type = "url"
        except Exception as exc:
            logger.error(f"网页抓取失败: {exc}")
            return (
                jsonify({"detail": f"网页抓取或解析失败：{str(exc) or '未知错误'}"}),
                500,
            )

    else:
        return (
            jsonify({"detail": "请至少提供 file、raw_text 或 url 其中之一作为输入。"}),
            400,
        )

    # 有图片 → 视觉模型主路径（OCR + 清洗在 study_generator 中完成）
    # 有文本 → 直接清洗后进入 spaCy
    if not page_images and not extracted_text:
        return jsonify({"detail": "未能从输入中提取到任何内容。"}), 400

    cleaned_text = clean_text(extracted_text) if extracted_text else ""
    if not cleaned_text:
        cleaned_text = ""
    # 生成学习资料
    study_materials = generate_study_materials(
        text=cleaned_text,
        target_language=target_language,
        level=level,
        purpose=purpose,
        page_images=page_images or None,
    )

    sentences = study_materials.get("sentences", [])

    # 保存句子结构到应用上下文，供划词查询使用（按 doc_id 隔离）
    doc_sentences = current_app.config.setdefault("DOC_SENTENCES", {})
    # 上传完成后才能拿到 doc.id，先暂存；commit 后再写入
    current_app.config["_PENDING_SENTENCES"] = sentences

    # 保存上传的文件
    if source_type == "file" and "file" in request.files:
        file = request.files["file"]
        file.seek(0)
        ext = os.path.splitext(file.filename)[1]
        filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        # 确保目录存在
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
    else:
        filepath = None

    doc_init = {
        "user_id": user_id,
        "title": title,
        "filename": filename,
        "source_type": source_type,
        "text_length": len(cleaned_text) if cleaned_text else 0,
        "target_language": target_language,
        "ocr_language_used": target_language,
        "level": level,
        "purpose": purpose,
        "original_url": filepath,
        "material": study_materials,
        "create_time": time.time(),
    }

    doc = Document(**doc_init)
    try:
        db.session.add(doc)
        db.session.commit()
        logger.info(f"数据上传成功！用户 {user_id} 文档 {doc.id}")
        # commit 后 doc.id 已生成，写入 DOC_SENTENCES
        pending = current_app.config.pop("_PENDING_SENTENCES", sentences)
        current_app.config.setdefault("DOC_SENTENCES", {})[str(doc.id)] = pending
    except Exception as e:
        db.session.rollback()
        logger.error(f"保存文档失败: {e}")
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except OSError:
                pass
        return jsonify({"error": str(e)}), 500

    return (
        jsonify(
            {
                "id": doc.id,
                "message": "Success",
                "sentences": sentences,
            }
        ),
        200,
    )


@bp.route("/list", methods=["GET"])
@require_auth
def list_docs():
    user_id = str(g.user_id)
    docs = Document.query.filter_by(user_id=user_id).all()
    return jsonify(
        [{"id": d.id, "title": d.title, "create_time": d.create_time} for d in docs]
    )


@bp.route("/query/<int:doc_id>", methods=["GET"])
@require_auth
def get_doc(doc_id):
    user_id = str(g.user_id)
    doc = Document.query.filter_by(id=doc_id, user_id=user_id).first()

    if not doc:
        return jsonify({"error": "Not found"}), 404

    material = doc.material or {}
    sentences = material.get("sentences", [])

    return jsonify(
        {
            "user_id": doc.user_id,
            "title": doc.title,
            "filename": doc.filename,
            "source_type": doc.source_type,
            "text_length": doc.text_length,
            "target_language": doc.target_language,
            "ocr_language_used": doc.target_language,
            "level": doc.level,
            "purpose": doc.purpose,
            "original_url": doc.original_url,
            "material": doc.material,
            "sentences": sentences,
            "create_time": doc.create_time,
        }
    )


@bp.route("/delete/<int:doc_id>", methods=["DELETE"])
@require_auth
def delete_doc(doc_id):
    user_id = str(g.user_id)
    doc = Document.query.filter_by(id=doc_id, user_id=user_id).first()
    if not doc:
        return jsonify({"error": "Not found"}), 404
    try:
        db.session.delete(doc)
        db.session.commit()
        return jsonify({"message": "Deleted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@bp.route("/rename/<int:doc_id>", methods=["PUT"])
@require_auth
def rename_doc(doc_id):
    user_id = str(g.user_id)
    data = request.get_json(silent=True) or {}
    new_title = data.get("title", "").strip()
    if not new_title:
        return jsonify({"error": "Title cannot be empty"}), 400

    doc = Document.query.filter_by(id=doc_id, user_id=user_id).first()
    if not doc:
        return jsonify({"error": "Not found"}), 404
    try:
        doc.title = new_title
        db.session.commit()
        return jsonify({"message": "Renamed"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500