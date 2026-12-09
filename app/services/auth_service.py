"""Business rules for accounts: registration, login and the tokens login issues."""

from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from .. import models
from . import ServiceError


def issue_token(user):
    config = current_app.config
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user["id"]),
        "username": user["username"],
        "role": user["role"],
        "iat": now,
        "exp": now + timedelta(minutes=config["TOKEN_TTL_MINUTES"]),
    }
    return jwt.encode(claims, config["JWT_SECRET"], algorithm=config["JWT_ALGORITHM"])


def _credentials(data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        raise ServiceError("username and password are required", 400)
    return username, password


def register(data):
    username, password = _credentials(data)
    if len(password) < 8:
        raise ServiceError("password must be at least 8 characters", 400)
    try:
        new_id = models.insert_user(username, generate_password_hash(password))
    except models.DuplicateError:
        raise ServiceError("that username is taken", 409)
    return models.user_to_dict(models.find_user(new_id))


def login(data):
    username, password = _credentials(data)
    row = models.find_user_by_username(username)
    # Same message whether the username or the password was wrong.
    if row is None or not check_password_hash(row["password_hash"], password):
        raise ServiceError("invalid username or password", 401)
    ttl = current_app.config["TOKEN_TTL_MINUTES"]
    return {
        "token": issue_token(row),
        "token_type": "Bearer",
        "expires_in": ttl * 60,
        "user": models.user_to_dict(row),
    }


def list_users():
    return [models.user_to_dict(r) for r in models.all_users()]
