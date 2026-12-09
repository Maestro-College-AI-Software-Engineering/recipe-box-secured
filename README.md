# Recipe Box API: checkpoint for BE105 Unit 2, Lesson 2

This is the recipe API **as it stands at the start of BE105 Unit 2, Lesson 2
("Read rows without writing SQL")**, which is the end of Lesson 1: the Unit 1
package with the database in `instance/recipes.db`, Flask-SQLAlchemy attached
through `app/extensions.py` and `init_app`, and `User` and `Recipe` model classes
matching the tables. Every endpoint still reads and writes through the
hand-written sqlite3 queries; Lesson 2 ports the recipe reads.

Use it if your own project is missing, broken, or has drifted from the
course's Flask + sqlite3 project. Save your own work first (commit it, or keep
the folder under another name).

## Start from this checkpoint

```
git clone --branch be105-u2-l2 https://github.com/Maestro-College-AI-Software-Engineering/recipe-box-secured.git recipe-box-u2-l2
cd recipe-box-u2-l2
git switch -c my-work
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then put a real secret in JWT_SECRET
python init_db.py
flask --app wsgi run
```

Smoke check, in a second terminal:

```
curl -s -X POST http://127.0.0.1:5000/register -H "Content-Type: application/json" -d '{"username": "maria", "password": "maria-pass-123"}'
curl -s -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d '{"username": "maria", "password": "maria-pass-123"}'
curl -s http://127.0.0.1:5000/recipes -H "Authorization: Bearer <token from login>"
```

Demo accounts (from `init_db.py`): admin / admin-pass-123, alice / alice-pass-123,
bob / bob-pass-123.

## Layout

```
wsgi.py                  create_app("development")
.env.example             JWT_SECRET, DATABASE_PATH, TEST_DATABASE_PATH, FLASK_DEBUG
instance/                the database files (created by init_db.py, gitignored)
init_db.py               creates and seeds the database
check_testing_app.py     the Unit 1 Lesson 9 test script (a second app for testing)
REFACTOR_PLAN.md         the acceptance list
app/__init__.py          create_app(config_name)
app/config.py            Config, DevelopmentConfig, TestingConfig, ProductionConfig
app/extensions.py        db = SQLAlchemy()
app/db.py                sqlite3 connection helpers and init_db(app)
app/models.py            User and Recipe model classes, plus every SQL query (users and recipes)
app/services/            recipe_service.py, auth_service.py (the business rules)
app/routes/              auth.py, recipes.py (HTTP in, JSON out)
app/middleware.py        the before_request token check and the decorators
```

Check the database: `sqlite3 instance/recipes.db ".tables"` lists `recipes` and `users`.

List rows through the models:

```
flask --app wsgi shell
>>> from app.models import User, Recipe
>>> from app.extensions import db
>>> db.session.scalars(db.select(User)).all()
>>> db.session.scalars(db.select(Recipe)).all()
```
