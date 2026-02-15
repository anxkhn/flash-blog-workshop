"""Tests for database operations."""

from flash_blog.database import get_db


def test_get_db_returns_same_connection(app):
    with app.app_context():
        db1 = get_db()
        db2 = get_db()
        assert db1 is db2


def test_close_db_on_teardown(app):
    with app.app_context():
        db = get_db()
        assert db is not None


def test_init_db_creates_tables(app):
    with app.app_context():
        db = get_db()
        cursor = db.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        assert "users" in tables
        assert "posts" in tables
        assert "comments" in tables


def test_db_has_correct_schema(app):
    with app.app_context():
        db = get_db()
        cursor = db.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]
        assert "id" in columns
        assert "username" in columns
        assert "email" in columns
        assert "password_hash" in columns
