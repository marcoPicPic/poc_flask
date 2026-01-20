"""Application configuration objects."""

from __future__ import annotations

from decouple import config


class BaseConfig:
    """Shared Flask configuration."""

    SECRET_KEY = config("SECRET_KEY", default="change-me")
    SQLALCHEMY_DATABASE_URI = config(
        "DATABASE_URL",
        default="postgresql+psycopg2://poc_user:poc_password@localhost:5433/poc_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 120
    BABEL_DEFAULT_LOCALE = config("BABEL_DEFAULT_LOCALE", default="fr")
    BABEL_DEFAULT_TIMEZONE = config("BABEL_DEFAULT_TIMEZONE", default="Europe/Paris")
    WTF_CSRF_TIME_LIMIT = None


class DevelopmentConfig(BaseConfig):
    """Config used locally by default."""

    DEBUG = True


class TestingConfig(BaseConfig):
    """Config for pytest runs."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(BaseConfig):
    """Config for real deployments."""

    DEBUG = False
