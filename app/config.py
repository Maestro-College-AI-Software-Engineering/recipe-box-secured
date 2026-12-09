import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def project_path(relative):
    """Database paths in .env are relative to the project folder."""
    return str(BASE_DIR / relative)


def sqlite_uri(path):
    # An absolute path: Flask-SQLAlchemy would read a relative sqlite:/// path
    # from inside instance/ and silently create an empty file there.
    return "sqlite:///" + path


class Config:
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = 60
    DATABASE = project_path(os.environ.get("DATABASE_PATH", "instance/recipes.db"))
    SQLALCHEMY_DATABASE_URI = sqlite_uri(DATABASE)
    DEBUG = os.environ.get("FLASK_DEBUG") == "1"
    CACHE_TYPE = "SimpleCache"  # in-process memory; each running app has its own
    CACHE_DEFAULT_TIMEOUT = 60
    RATELIMIT_STORAGE_URI = "memory://"  # in-process memory; resets when the app restarts
    RATELIMIT_HEADERS_ENABLED = True


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    CACHE_DEFAULT_TIMEOUT = 5
    DATABASE = project_path(os.environ.get("TEST_DATABASE_PATH", "instance/test.db"))
    SQLALCHEMY_DATABASE_URI = sqlite_uri(DATABASE)


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
