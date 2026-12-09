"""Data access for users and recipes: every SQL string in the app lives here."""

import sqlite3

from .db import get_db


class DuplicateError(Exception):
    """A UNIQUE column (username, recipe title) already holds this value."""


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "user_id": row["user_id"],
    }


def user_to_dict(row):
    # Never include password_hash in a response.
    return {"id": row["id"], "username": row["username"], "role": row["role"]}


# --- recipes --------------------------------------------------------------------


def all_recipes():
    return get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()


def public_recipes():
    return get_db().execute(
        "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
    ).fetchall()


def recipes_visible_to(user_id):
    return get_db().execute(
        "SELECT * FROM recipes WHERE is_public = 1 OR user_id = ? ORDER BY id",
        (user_id,),
    ).fetchall()


def find_recipe(recipe_id):
    return get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()


def insert_recipe(title, ingredients, instructions, is_public, user_id):
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, user_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (title, ingredients, instructions, is_public, user_id),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise DuplicateError()
    return cur.lastrowid


def update_recipe(recipe_id, changes):
    db = get_db()
    fields = ", ".join(f"{column} = ?" for column in changes)
    try:
        db.execute(
            f"UPDATE recipes SET {fields} WHERE id = ?",
            [*changes.values(), recipe_id],
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise DuplicateError()


def delete_recipe(recipe_id):
    db = get_db()
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()


# --- users ----------------------------------------------------------------------


def all_users():
    return get_db().execute("SELECT * FROM users ORDER BY id").fetchall()


def find_user(user_id):
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def find_user_by_username(username):
    return get_db().execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()


def insert_user(username, password_hash):
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'user')",
            (username, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise DuplicateError()
    return cur.lastrowid
