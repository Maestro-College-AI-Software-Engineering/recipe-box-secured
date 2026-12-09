"""Checks that run at the boundary, before any route: who is calling, and may they."""

from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def load_current_user():
    """Runs before EVERY request. Reads the Authorization header once, verifies
    the token, and stores the identity on g so routes never repeat this code.
    A missing header is fine (anonymous request); a present-but-bad token is not.
    """
    g.current_user = None
    header = request.headers.get("Authorization", "")
    if not header:
        return None
    if not header.startswith("Bearer "):
        return jsonify({"error": "authorization header must be 'Bearer <token>'"}), 401
    token = header[len("Bearer "):]
    config = current_app.config
    try:
        claims = jwt.decode(token, config["JWT_SECRET"], algorithms=[config["JWT_ALGORITHM"]])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token expired, please log in again"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401
    g.current_user = {
        "id": int(claims["sub"]),
        "username": claims["username"],
        "role": claims["role"],
    }
    return None


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.current_user is None:
            return jsonify({"error": "authentication required"}), 401
        return view(*args, **kwargs)

    return wrapper


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if g.current_user["role"] != "admin":
            return jsonify({"error": "admin role required"}), 403
        return view(*args, **kwargs)

    return wrapper
