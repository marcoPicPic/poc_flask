import pytest

from app.services.user_service import UserService


def test_create_user(user_service: UserService):
    payload = {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "locale": "fr",
        "active": True,
        "password": "password123",
    }

    user = user_service.create_user(payload)

    assert user.id is not None
    assert user.email == payload["email"]


def test_statistics_are_cached(user_service: UserService):
    user_service.bulk_create(
        [
            {
                "email": "a@example.com",
                "first_name": "Alice",
                "last_name": "Martin",
                "locale": "fr",
                "active": True,
            },
            {
                "email": "b@example.com",
                "first_name": "Bob",
                "last_name": "Durand",
                "locale": "en",
                "active": False,
            },
        ]
    )

    stats = user_service.statistics()

    assert stats["total"] == 2
    assert stats["actives"] == 1


def test_rejects_password_longer_than_72(user_service: UserService):
    payload = {
        "email": "long@example.com",
        "first_name": "Long",
        "last_name": "Pass",
        "locale": "fr",
        "active": True,
        "password": "x" * 73,
    }
    with pytest.raises(ValueError):
        user_service.create_user(payload)


def test_update_user_purges_cache(user_service: UserService):
    user_service.bulk_create(
        [
            {
                "email": "active@example.com",
                "first_name": "Active",
                "last_name": "User",
                "locale": "fr",
                "active": True,
            }
        ]
    )

    stats = user_service.statistics()
    assert stats["actives"] == 1

    user = user_service.list_users()[0]
    user_service.update_user(user, {"active": False})

    refreshed = user_service.statistics()
    assert refreshed["actives"] == 0
