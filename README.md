# Recipe Box API: checkpoint for BE105 Unit 1, Lesson 8

This is the recipe API **as it stands at the start of BE105 Unit 1, Lesson 8
("Give routes one job")**: a package with an application factory
(`create_app(config_name)`), configuration classes, secrets in `.env`, and two
blueprints. The route handlers in `app/routes/auth.py` and `app/routes/recipes.py`
still parse the request, run the sqlite3 queries and build the response in one
body, and the `before_request` check and the ownership/admin decorators are still
in `app/__init__.py`. Lesson 8 separates them.

Use it if your own project is missing, broken, or has drifted from the
course's Flask + sqlite3 project. Save your own work first (commit it, or keep
the folder under another name).

## Start from this checkpoint

```
git clone --branch be105-u1-l8 https://github.com/Maestro-College-AI-Software-Engineering/recipe-box-secured.git recipe-box-u1-l8
cd recipe-box-u1-l8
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
app/__init__.py          create_app(config_name), database helpers, token check, decorators
app/config.py            Config, DevelopmentConfig, TestingConfig, ProductionConfig
app/routes/              auth.py, recipes.py (handlers with their SQL inline)
```
