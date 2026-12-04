from flask import Blueprint, request, jsonify, current_app
from ..services.word_service import WordLookupService
from ..models.database_model import Document
from ..utils.logger import get_logger
import time

logger = get_logger(__name__)
bp = Blueprint('word', __name__, url_prefix='/api/word')


def _get_sentences(doc_id):
    """获取文档的 sentences 数据（带缓存）"""
    if not doc_id:
        return None
    doc_sentences = current_app.config.get('DOC_SENTENCES', {})
    sentences = doc_sentences.get(str(doc_id))
    if sentences is None:
        doc = Document.query.get(doc_id)
        if doc and doc.material:
            sentences = doc.material.get('sentences', [])
            if sentences:
                doc_sentences[str(doc_id)] = sentences
                current_app.config['DOC_SENTENCES'] = doc_sentences
    return sentences


@bp.route('/lookup', methods=['POST'])
def lookup():
    """划词查询 - 优先 token_id，兼容 char_pos"""
    start = time.time()

    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供参数'}), 400

    token_id = data.get('token_id')
    char_pos = data.get('char_pos')
    doc_id = data.get('doc_id')
    language = data.get('language', 'spanish')

    if not doc_id:
        return jsonify({'error': '需要 doc_id'}), 400

    sentences = _get_sentences(doc_id)
    if not sentences:
        return jsonify({'error': '文档数据不存在'}), 404

    service = WordLookupService(sentences, language)
    token_data = None

    # 1. 优先使用 token_id
    if token_id:
        token_data = service.lookup_by_token_id(token_id)
        if not token_data:
            return jsonify({'error': f'未找到 token_id: {token_id}'}), 404

    # 2. 兼容旧的 char_pos
    elif char_pos is not None:
        try:
            char_pos = int(char_pos)
            token_data = service.lookup_by_position(char_pos)
            if not token_data:
                return jsonify({'error': f'未找到位置 {char_pos} 对应的词'}), 404
        except (TypeError, ValueError):
            return jsonify({'error': 'char_pos 必须为整数'}), 400

    else:
        return jsonify({'error': '需要 token_id 或 char_pos'}), 400

    result = service.get_local_data(token_data)
    result['_time'] = int((time.time() - start) * 1000)
    return jsonify(result)


@bp.route('/deep', methods=['POST'])
def deep():
    """深度解析 - 调LLM"""
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供参数'}), 400

    token_id = data.get('token_id')
    doc_id = data.get('doc_id')
    language = data.get('language', 'spanish')

    if not token_id:
        return jsonify({'error': '需要 token_id'}), 400
    if not doc_id:
        return jsonify({'error': '需要 doc_id'}), 400

    sentences = _get_sentences(doc_id)
    if not sentences:
        return jsonify({'error': '文档数据不存在'}), 404

    service = WordLookupService(sentences, language)
    token_data = service.lookup_by_token_id(token_id)

    if not token_data:
        return jsonify({'error': f'未找到 token_id: {token_id}'}), 404

    result = service.get_llm_enhanced(token_data)
    return jsonify(result or {'error': '解析失败'})


@bp.route('/languages', methods=['GET'])
def languages():
    return jsonify({
        'supported': [
            {'code': 'es', 'name': '西班牙语'},
            {'code': 'fr', 'name': '法语'},
            {'code': 'ru', 'name': '俄语'},
            {'code': 'en', 'name': '英语'}
        ],
        'default': 'es'
    })