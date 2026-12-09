import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def project_path(relative):
    """Database paths in .env are relative to the project folder."""
    return str(BASE_DIR / relative)


class Config:
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = 60
    DATABASE = project_path(os.environ.get("DATABASE_PATH", "recipes.db"))
    DEBUG = os.environ.get("FLASK_DEBUG") == "1"


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DATABASE = project_path(os.environ.get("TEST_DATABASE_PATH", "test.db"))


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
