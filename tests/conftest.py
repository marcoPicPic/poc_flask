import pytest

from app import create_app
from app.extensions import db
from app.extensions import cache
from app.models.user import User
from app.services.user_service import UserService


@pytest.fixture()
def app():
    app = create_app("app.config.TestingConfig")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def runner(app):
    return app.test_cli_runner()


@pytest.fixture()
def user_service(app):
    return UserService()


@pytest.fixture(autouse=True)
def clear_cache(app):
    cache.clear()
    yield
    cache.clear()
