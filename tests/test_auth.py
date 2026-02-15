"""Tests for authentication routes."""


def test_register_page_loads(client):
    response = client.get("/auth/register")
    assert response.status_code == 200
    assert b"Create Account" in response.data


def test_login_page_loads(client):
    response = client.get("/auth/login")
    assert response.status_code == 200
    assert b"Login" in response.data


def test_register_new_user(client):
    response = client.post(
        "/auth/register",
        data={
            "username": "newuser",
            "email": "new@example.com",
            "password": "password12345",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Registration successful" in response.data


def test_register_duplicate_username(client):
    client.post(
        "/auth/register",
        data={
            "username": "dupuser",
            "email": "dup@example.com",
            "password": "password12345",
        },
    )
    response = client.post(
        "/auth/register",
        data={
            "username": "dupuser",
            "email": "another@example.com",
            "password": "password12345",
        },
    )
    assert b"already exists" in response.data


def test_login_valid_user(client):
    client.post(
        "/auth/register",
        data={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "password12345",
        },
    )
    response = client.post(
        "/auth/login",
        data={
            "username": "loginuser",
            "password": "password12345",
        },
        follow_redirects=True,
    )
    assert b"Welcome back" in response.data


def test_login_invalid_password(client):
    client.post(
        "/auth/register",
        data={
            "username": "badpassuser",
            "email": "badpass@example.com",
            "password": "correctpassword",
        },
    )
    response = client.post(
        "/auth/login",
        data={
            "username": "badpassuser",
            "password": "wrongpassword",
        },
    )
    assert b"Invalid username or password" in response.data


def test_logout(auth_client):
    response = auth_client.get("/auth/logout", follow_redirects=True)
    assert b"logged out" in response.data


def test_profile_requires_login(client):
    response = client.get("/auth/profile", follow_redirects=True)
    assert b"Please log in" in response.data


def test_profile_accessible_when_logged_in(auth_client):
    response = auth_client.get("/auth/profile")
    assert response.status_code == 200
    assert b"Profile" in response.data


def test_register_missing_fields(client):
    response = client.post(
        "/auth/register",
        data={
            "username": "",
            "email": "",
            "password": "",
        },
    )
    assert b"All fields are required" in response.data


def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        data={
            "username": "shortpass",
            "email": "short@example.com",
            "password": "short",
        },
    )
    assert b"at least 8 characters" in response.data
