def _login(client, user_service):
    user = user_service.create_user(
        {
            "email": "admin@example.com",
            "first_name": "Admin",
            "last_name": "User",
            "locale": "fr",
            "active": True,
            "password": "motdepasse123",
        }
    )
    with client.session_transaction() as session:
        session["_user_id"] = str(user.id)
        session["_fresh"] = True
    return user


def test_users_list_accessible(client, user_service):
    _login(client, user_service)

    response = client.get("/users/")
    assert response.status_code == 200
    assert b"Utilisateurs" in response.data


def test_create_user_flow(client, user_service):
    _login(client, user_service)

    form_data = {
        "email": "new@example.com",
        "first_name": "New",
        "last_name": "User",
        "locale": "fr",
        "active": "y",
        "password": "motdepasse123",
    }
    response = client.post(
        "/users/create",
        data=form_data,
        follow_redirects=True,
    )

    assert response.status_code == 200
    users = user_service.list_users(search="new@example.com")
    assert len(users) == 1
