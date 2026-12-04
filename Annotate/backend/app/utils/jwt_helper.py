"""
JWT 工具：颁发、解析、鉴权装饰器
"""
import time
import jwt
import os
from functools import wraps
from flask import request, jsonify, g
from ..utils.logger import get_logger

logger = get_logger(__name__)

ACCESS_TTL  = 86400       # access_token 有效期 24h
REFRESH_TTL = 86400 * 30  # refresh_token 有效期 30d


def _secret() -> str:
    return os.getenv("SECRET_KEY", "change-this-in-production")


def generate_tokens(user) -> dict:
    """生成 access_token 和 refresh_token"""
    now = int(time.time())
    access_payload = {
        "sub":      str(user.id),
        "username": user.username,
        "type":     "access",
        "iat":      now,
        "exp":      now + ACCESS_TTL,
    }
    refresh_payload = {
        "sub":  str(user.id),
        "type": "refresh",
        "iat":  now,
        "exp":  now + REFRESH_TTL,
    }
    access_token  = jwt.encode(access_payload,  _secret(), algorithm="HS256")
    refresh_token = jwt.encode(refresh_payload, _secret(), algorithm="HS256")
    return {
        "access_token":  access_token,
        "refresh_token": refresh_token,
        "expires_in":    ACCESS_TTL,
    }


def decode_token(token: str) -> dict:
    """
    解析 token，返回 payload。
    失败抛出 jwt.PyJWTError 子类。
    """
    return jwt.decode(token, _secret(), algorithms=["HS256"])


def require_auth(f):
    """
    装饰器：验证 Authorization: Bearer <access_token>
    成功后将 user_id 注入 g.user_id，username 注入 g.username。
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "缺少认证 token"}), 401
        token = auth_header[7:]
        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token 已过期"}), 401
        except jwt.PyJWTError:
            return jsonify({"error": "token 无效"}), 401

        if payload.get("type") != "access":
            return jsonify({"error": "请使用 access_token"}), 401

        g.user_id  = int(payload["sub"])
        g.username = payload.get("username", "")
        return f(*args, **kwargs)
    return decorated


def require_refresh(f):
    """装饰器：验证 refresh_token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "缺少 refresh_token"}), 401
        token = auth_header[7:]
        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "refresh_token 已过期，请重新登录"}), 401
        except jwt.PyJWTError:
            return jsonify({"error": "refresh_token 无效"}), 401

        if payload.get("type") != "refresh":
            return jsonify({"error": "请使用 refresh_token"}), 401

        g.user_id = int(payload["sub"])
        return f(*args, **kwargs)
    return decorated
