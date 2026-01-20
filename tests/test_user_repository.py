from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService


def test_list_filters_by_search_and_locale(user_service: UserService):
    user_service.bulk_create(
        [
            {
                "email": "alice@example.com",
                "first_name": "Alice",
                "last_name": "Durand",
                "locale": "fr",
                "active": True,
            },
            {
                "email": "bob@example.com",
                "first_name": "Bob",
                "last_name": "Smith",
                "locale": "en",
                "active": True,
            },
            {
                "email": "carol@example.com",
                "first_name": "Carol",
                "last_name": "Jones",
                "locale": "en",
                "active": False,
            },
        ]
    )

    repository = user_service.repository if isinstance(user_service.repository, UserRepository) else UserRepository()

    results_search = repository.list(search="ALICE")
    assert len(results_search) == 1
    assert results_search[0].email == "alice@example.com"

    results_locale = repository.list(locale="en")
    emails = {user.email for user in results_locale}
    assert emails == {"bob@example.com", "carol@example.com"}
