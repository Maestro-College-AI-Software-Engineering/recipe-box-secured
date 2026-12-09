"""Create the database from migrations/ and seed it. Run once after cloning:
    python init_db.py

Applies every recorded migration to the file DATABASE_PATH (.env) points at
(the same as `flask --app wsgi db upgrade`), then seeds three demo accounts and
three recipes, one of them private, if the database has no users yet.
Passwords are stored ONLY as werkzeug hashes.
"""

from pathlib import Path

from flask_migrate import upgrade
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Recipe, User

USERS = [
    ("admin", "admin-pass-123", "admin"),
    ("alice", "alice-pass-123", "user"),
    ("bob", "bob-pass-123", "user"),
]

RECIPES = [
    # (title, ingredients, instructions, is_public, owner username)
    (
        "Shakshuka",
        "eggs, tomatoes, peppers, onion, cumin, paprika",
        "Simmer the sauce, crack in the eggs, cover until just set.",
        1,
        "alice",
    ),
    (
        "Overnight oats",
        "rolled oats, milk, yogurt, chia seeds, honey",
        "Stir everything together and refrigerate overnight.",
        1,
        "bob",
    ),
    (
        "Secret family hot sauce",
        "habaneros, garlic, vinegar, a secret ingredient",
        "If we wrote it down here, it wouldn't be a secret.",
        0,
        "alice",
    ),
]

app = create_app("development")
database = Path(app.config["DATABASE"])
database.parent.mkdir(parents=True, exist_ok=True)

with app.app_context():
    upgrade()  # brings the database to the latest migration
    existing = db.session.scalar(db.select(db.func.count()).select_from(User))
    if existing == 0:
        users = {}
        for username, password, role in USERS:
            users[username] = User(
                username=username, password_hash=generate_password_hash(password), role=role
            )
            db.session.add(users[username])
        for title, ingredients, instructions, is_public, owner in RECIPES:
            db.session.add(
                Recipe(
                    title=title,
                    ingredients=ingredients,
                    instructions=instructions,
                    is_public=is_public,
                    owner=users[owner],
                )
            )
        db.session.commit()
        print(f"Created {database.name}: {len(USERS)} users and {len(RECIPES)} recipes.")
        print("Demo logins: " + ", ".join(f"{u} / {p}" for (u, p, _) in USERS))
    else:
        print(f"{database.name} already has {existing} users - nothing to do.")
