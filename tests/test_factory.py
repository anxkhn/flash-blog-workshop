"""Tests for the application factory."""


def test_app_creates(app):
    assert app is not None


def test_app_has_correct_name(app):
    assert app.name == "flash_blog"


def test_app_is_testing(app):
    assert app.config["TESTING"] is True


def test_app_uses_memory_db(app):
    assert app.config["DATABASE_PATH"] == ":memory:"
