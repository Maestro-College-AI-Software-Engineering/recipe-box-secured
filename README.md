# Recipe Box API: checkpoint for BE105 Unit 2, Lesson 5

This is the recipe API **as it stands at the start of BE105 Unit 2, Lesson 5
("Set up migrations on a live database")**, which is the end of Lesson 4: `Recipe.user_id` is a foreign key to `users.id`, `User.recipes` and `Recipe.owner` form a one-to-many relationship, and the ownership check and the owner-filtered listing navigate it. SQLite enforces the foreign key (see `app/extensions.py`). There is no `migrations/` folder yet; `init_db.py` creates the tables by hand, as Unit 1 did, which is the database Lesson 5 starts from.

Use it if your own project is missing, broken, or has drifted from the
course's Flask project. Save your own work first (commit it, or keep the
folder under another name).

## Start from this checkpoint

```
git clone --branch be105-u2-l5 https://github.com/Maestro-College-AI-Software-Engineering/recipe-box-secured.git recipe-box-u2-l5
cd recipe-box-u2-l5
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
app/extensions.py        db = SQLAlchemy(), plus the SQLite foreign-key switch
app/models.py            User and Recipe, with the foreign key and the one-to-many relationship
app/services/            recipe_service.py, auth_service.py (the business rules, through the ORM)
app/routes/              auth.py, recipes.py (HTTP in, JSON out)
app/middleware.py        the before_request token check and the decorators
```
