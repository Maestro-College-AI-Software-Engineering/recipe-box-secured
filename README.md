# Recipe Box API: checkpoint for BE105 Unit 2, Lesson 1

This is the recipe API **as it stands at the start of BE105 Unit 2, Lesson 1
("Wire Flask-SQLAlchemy with init_app")**, which is the end of Unit 1: an
application factory, configuration classes, blueprints for auth and recipes,
services, a data module and middleware, with every query still hand-written
in sqlite3. The database file is still `recipes.db` beside `wsgi.py`;
Lesson 1 moves it into `instance/`.

Use it if your own project is missing, broken, or has drifted from the
course's Flask + sqlite3 project. Save your own work first (commit it, or keep
the folder under another name).

## Start from this checkpoint

```
git clone --branch be105-u2-l1 https://github.com/Maestro-College-AI-Software-Engineering/recipe-box-secured.git recipe-box-u2-l1
cd recipe-box-u2-l1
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
init_db.py               creates and seeds the database
check_testing_app.py     the Unit 1 Lesson 9 test script (a second app for testing)
REFACTOR_PLAN.md         the acceptance list
app/__init__.py          create_app(config_name)
app/config.py            Config, DevelopmentConfig, TestingConfig, ProductionConfig
app/db.py                sqlite3 connection helpers and init_db(app)
app/models.py            every SQL query (users and recipes)
app/services/            recipe_service.py, auth_service.py (the business rules)
app/routes/              auth.py, recipes.py (HTTP in, JSON out)
app/middleware.py        the before_request token check and the decorators
```

The Unit 1 challenge also asks for one new endpoint of your choice; this
checkpoint doesn't include one.
