import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from dotenv import load_dotenv
from flask import Flask, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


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


def load_current_user():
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


def is_owner_or_admin(recipe):
    user = g.current_user
    return user is not None and (
        user["id"] == recipe["user_id"] or user["role"] == "admin"
    )


def user_to_dict(row):
    return {"id": row["id"], "username": row["username"], "role": row["role"]}


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "user_id": row["user_id"],
    }


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config["CONFIG_NAME"] = config_name
    app.config["DEBUG"] = True
    app.config["DATABASE"] = "recipes.db"
    app.config["JWT_ALGORITHM"] = "HS256"
    app.config["TOKEN_TTL_MINUTES"] = 60
    app.config["JWT_SECRET"] = os.environ.get("JWT_SECRET")
    if not app.config["JWT_SECRET"]:
        raise RuntimeError(
            "JWT_SECRET is not set. Copy .env.example to .env and put a long random secret in it."
        )

    app.teardown_appcontext(close_db)
    app.before_request(load_current_user)

    # --- routes: accounts ---

    @app.get("/")
    def hello():
        return jsonify(
            {
                "message": "Recipe Box API (secured)",
                "recipes": "/recipes",
                "register": "POST /register",
                "login": "POST /login",
            }
        )

    @app.post("/register")
    def register():
        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400
        if len(password) < 8:
            return jsonify({"error": "password must be at least 8 characters"}), 400
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'user')",
                (username, generate_password_hash(password)),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "that username is taken"}), 409
        row = db.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        return jsonify(user_to_dict(row)), 201

    @app.post("/login")
    def login():
        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400
        row = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        if row is None or not check_password_hash(row["password_hash"], password):
            return jsonify({"error": "invalid username or password"}), 401
        return jsonify(
            {
                "token": issue_token(row),
                "token_type": "Bearer",
                "expires_in": 60 * 60,
                "user": user_to_dict(row),
            }
        )

    @app.get("/me")
    @login_required
    def me():
        return jsonify(g.current_user)

    @app.get("/users")
    @admin_required
    def list_users():
        rows = get_db().execute("SELECT * FROM users ORDER BY id").fetchall()
        return jsonify([user_to_dict(r) for r in rows])

    # --- routes: recipes ---

    @app.get("/recipes")
    def list_recipes():
        db = get_db()
        user = g.current_user
        if user is None:
            rows = db.execute(
                "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
            ).fetchall()
        elif user["role"] == "admin":
            rows = db.execute("SELECT * FROM recipes ORDER BY id").fetchall()
        else:
            rows = db.execute(
                "SELECT * FROM recipes WHERE is_public = 1 OR user_id = ? ORDER BY id",
                (user["id"],),
            ).fetchall()
        return jsonify([recipe_to_dict(r) for r in rows])

    @app.get("/recipes/<int:recipe_id>")
    def get_recipe(recipe_id):
        row = get_db().execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        if not row["is_public"]:
            if g.current_user is None:
                return jsonify({"error": "authentication required"}), 401
            if not is_owner_or_admin(row):
                return jsonify({"error": "this recipe is private"}), 403
        return jsonify(recipe_to_dict(row))

    @app.post("/recipes")
    @login_required
    def create_recipe():
        data = request.get_json(silent=True)
        if not data or not data.get("title") or not data.get("ingredients"):
            return jsonify({"error": "title and ingredients are required"}), 400
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO recipes (title, ingredients, instructions, is_public, user_id)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    data["title"],
                    data["ingredients"],
                    data.get("instructions", ""),
                    1 if data.get("is_public", True) else 0,
                    g.current_user["id"],
                ),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409
        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return jsonify(recipe_to_dict(row)), 201

    @app.patch("/recipes/<int:recipe_id>")
    @login_required
    def update_recipe(recipe_id):
        db = get_db()
        row = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        if not is_owner_or_admin(row):
            return jsonify({"error": "you can only edit your own recipes"}), 403
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "a JSON body is required"}), 400
        fields, values = [], []
        for column in ("title", "ingredients", "instructions"):
            if column in data:
                fields.append(f"{column} = ?")
                values.append(data[column])
        if "is_public" in data:
            fields.append("is_public = ?")
            values.append(1 if data["is_public"] else 0)
        if not fields:
            return jsonify({"error": "nothing to update"}), 400
        values.append(recipe_id)
        try:
            db.execute(f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values)
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409
        row = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
        return jsonify(recipe_to_dict(row))

    @app.delete("/recipes/<int:recipe_id>")
    @login_required
    def delete_recipe(recipe_id):
        db = get_db()
        row = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        if not is_owner_or_admin(row):
            return jsonify({"error": "you can only delete your own recipes"}), 403
        db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        db.commit()
        return "", 204

    return app
