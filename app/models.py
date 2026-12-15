"""Users and recipes.

The ORM classes below match the existing tables column for column. Every query
for recipe reads now goes through the ORM (app/services/recipe_service.py);
recipe writes and every user query still use the hand-written sqlite3
functions further down until Lesson 3.
"""

import sqlite3

from .db import get_db
from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.Text, nullable=False, unique=True)
    password_hash = db.Column(db.Text, nullable=False)
    role = db.Column(db.Text, nullable=False, default="user")

    def __repr__(self):
        return f"<User {self.id} {self.username}>"


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.Text, nullable=False, unique=True)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    user_id = db.Column(db.Integer, nullable=False)  # the owner; Lesson 4 adds the foreign key

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "ingredients": self.ingredients,
            "instructions": self.instructions,
            "is_public": bool(self.is_public),
            "user_id": self.user_id,
        }

    def __repr__(self):
        return f"<Recipe {self.id} {self.title}>"


# --- hand-written queries (sqlite3): recipe writes and users, until Lesson 3 ----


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


def find_recipe(recipe_id):
    # Used by the write paths (create, update, delete), which Lesson 3 ports.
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
