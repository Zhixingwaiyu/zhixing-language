"""
认证路由
  POST /api/auth/register   注册
  POST /api/auth/login      登录
  POST /api/auth/refresh    刷新 access_token
  GET  /api/auth/me         获取当前用户信息
  POST /api/auth/logout     登出（客户端丢弃 token）
"""
import re
import time
from flask import Blueprint, request, jsonify, g

from ..extension import db
from ..models.user import User
from ..utils.jwt_helper import generate_tokens, decode_token, require_auth, require_refresh
from ..utils.logger import get_logger

logger = get_logger(__name__)
bp = Blueprint("auth", __name__, url_prefix="/api/auth")


# -----------------------------------------------------------------------
# 工具
# -----------------------------------------------------------------------

def _validate_password(password: str) -> str | None:
    """返回错误信息，None 表示通过"""
    if len(password) < 8:
        return "密码长度不能少于 8 位"
    if not re.search(r"[A-Za-z]", password):
        return "密码必须包含字母"
    if not re.search(r"\d", password):
        return "密码必须包含数字"
    return None


def _validate_email(email: str) -> bool:
    return bool(re.match(r"^[^@]+@[^@]+\.[^@]+$", email))


# -----------------------------------------------------------------------
# 注册
# -----------------------------------------------------------------------

@bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "请提供 JSON 参数"}), 400

    username = (data.get("username") or "").strip()
    email    = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not username or not email or not password:
        return jsonify({"error": "username、email、password 均为必填项"}), 400

    if len(username) < 3 or len(username) > 64:
        return jsonify({"error": "用户名长度须在 3-64 位之间"}), 400

    if not _validate_email(email):
        return jsonify({"error": "邮箱格式不正确"}), 400

    err = _validate_password(password)
    if err:
        return jsonify({"error": err}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "用户名已被占用"}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "邮箱已被注册"}), 409

    user = User(username=username, email=email, auth_provider="local")
    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
        logger.info(f"新用户注册: {username}")
    except Exception:
        db.session.rollback()
        logger.exception("注册写库失败")
        return jsonify({"error": "注册失败，请稍后重试"}), 500

    return jsonify(user.to_dict()), 201


# -----------------------------------------------------------------------
# 登录
# -----------------------------------------------------------------------

@bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "请提供 JSON 参数"}), 400

    identifier = (data.get("username_or_email") or "").strip()
    password   = data.get("password") or ""

    if not identifier or not password:
        return jsonify({"error": "请提供用户名/邮箱和密码"}), 400

    # 邮箱或用户名均可登录
    if "@" in identifier:
        user = User.query.filter_by(email=identifier.lower()).first()
    else:
        user = User.query.filter_by(username=identifier).first()

    # 统一错误信息，防止用户名枚举
    if not user or not user.check_password(password):
        return jsonify({"error": "用户名或密码错误"}), 401

    if not user.is_active:
        return jsonify({"error": "账号已被禁用"}), 403

    user.last_login = time.time()
    db.session.commit()

    tokens = generate_tokens(user)
    logger.info(f"用户登录: {user.username}")
    return jsonify(tokens), 200


# -----------------------------------------------------------------------
# 刷新 token
# -----------------------------------------------------------------------

@bp.route("/refresh", methods=["POST"])
@require_refresh
def refresh():
    user = User.query.get(g.user_id)
    if not user or not user.is_active:
        return jsonify({"error": "用户不存在或已禁用"}), 401

    tokens = generate_tokens(user)
    return jsonify({
        "access_token": tokens["access_token"],
        "expires_in":   tokens["expires_in"],
    }), 200


# -----------------------------------------------------------------------
# 获取当前用户
# -----------------------------------------------------------------------

@bp.route("/me", methods=["GET"])
@require_auth
def me():
    user = User.query.get(g.user_id)
    if not user:
        return jsonify({"error": "用户不存在"}), 404
    return jsonify(user.to_dict()), 200


# -----------------------------------------------------------------------
# 登出
# -----------------------------------------------------------------------

@bp.route("/logout", methods=["POST"])
@require_auth
def logout():
    # JWT 无状态，客户端丢弃 token 即可
    # 如需服务端黑名单，可在此将 jti 写入 Redis
    logger.info(f"用户登出: {g.username}")
    return jsonify({"message": "已登出"}), 200
