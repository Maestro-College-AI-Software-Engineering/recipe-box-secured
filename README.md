# Recipe Box API: checkpoint for BE105 Unit 1, Lesson 7

This is the recipe API **as it stands at the start of BE105 Unit 1, Lesson 7
("Blueprints and URL prefixes")**: a package with an application factory
(`create_app(config_name)`), configuration classes and secrets in `.env`. All ten
routes are still defined inside `create_app` in `app/__init__.py`. Lesson 7 moves
them into two blueprints, `app/routes/auth.py` and `app/routes/recipes.py`,
without changing any URL.

The token check, the decorators (`login_required`, `admin_required`,
`is_owner_or_admin`) and the database helpers sit above `create_app`. They stay
where they are in this lesson; the blueprints import what they need from the package.
Import the blueprints inside `create_app`, right before you register them: importing
them at the top of `app/__init__.py` stops the app with a circular import error.

Use it if your own project is missing, broken, or has drifted from the
course's Flask + sqlite3 project. Save your own work first (commit it, or keep
the folder under another name).

## Start from this checkpoint

```
git clone --branch be105-u1-l7 https://github.com/Maestro-College-AI-Software-Engineering/recipe-box-secured.git recipe-box-u1-l7
cd recipe-box-u1-l7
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
.env.example             JWT_SECRET, DATABASE_PATH, FLASK_DEBUG
init_db.py               creates and seeds recipes.db
REFACTOR_PLAN.md         the acceptance list
app/__init__.py          create_app(config_name) with all ten routes; database helpers, token check, decorators
app/config.py            Config, DevelopmentConfig, TestingConfig, ProductionConfig
```
