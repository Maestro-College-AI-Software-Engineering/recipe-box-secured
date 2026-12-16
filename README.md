# Recipe Box API: checkpoint for BE105 Unit 1, Lesson 5

This is the recipe API **as it stands at the start of BE105 Unit 1, Lesson 5
("One codebase, three environments")**: a package with an application factory,
`create_app(config_name)`, started through `wsgi.py`. The settings are still
hard-coded inside `create_app`: debug is always on, the database is always
`recipes.db`, and the JWT secret is read from the environment right there.
Lesson 5 moves those settings into `app/config.py`.

Use it if your own project is missing, broken, or has drifted from the
course's Flask + sqlite3 project. Save your own work first (commit it, or keep
the folder under another name).

## Start from this checkpoint

```
git clone --branch be105-u1-l5 https://github.com/Maestro-College-AI-Software-Engineering/recipe-box-secured.git recipe-box-u1-l5
cd recipe-box-u1-l5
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
.env.example             JWT_SECRET
init_db.py               creates and seeds recipes.db
REFACTOR_PLAN.md         the acceptance list
app/__init__.py          create_app(config_name) with all ten routes; database helpers, token check, decorators
```
