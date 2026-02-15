"""Test configuration and fixtures."""

import pytest

from flash_blog import create_app
from flash_blog.config import TestConfig


@pytest.fixture(scope="session")
def app():
    app = create_app(TestConfig)
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def runner(app):
    return app.test_cli_runner()


@pytest.fixture
def auth_client(client):
    client.post(
        "/auth/register",
        data={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword123",
        },
    )
    client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "testpassword123",
        },
    )
    return client
