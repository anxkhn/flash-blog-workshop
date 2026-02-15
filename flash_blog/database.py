"""Database utilities for Flash-Blog."""

import sqlite3

from flask import current_app, g


def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        if db_path == ":memory:":
            g.db = sqlite3.connect(db_path, check_same_thread=False)
            g._is_memory_db = True
        else:
            g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None and not g.get("_is_memory_db", False):
        db.close()


def init_db(app):
    with app.app_context():
        db = get_db()
        db.executescript(_get_schema())
        db.commit()
    app.teardown_appcontext(close_db)


def _get_schema():
    return """
    DROP TABLE IF EXISTS users;
    DROP TABLE IF EXISTS posts;
    DROP TABLE IF EXISTS comments;
    
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        bio TEXT DEFAULT ''
    );
    
    CREATE TABLE posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        author_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        published BOOLEAN DEFAULT 1,
        views INTEGER DEFAULT 0,
        FOREIGN KEY (author_id) REFERENCES users (id)
    );
    
    CREATE TABLE comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        author_id INTEGER NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (post_id) REFERENCES posts (id),
        FOREIGN KEY (author_id) REFERENCES users (id)
    );
    
    CREATE INDEX idx_posts_author ON posts(author_id);
    CREATE INDEX idx_posts_created ON posts(created_at);
    CREATE INDEX idx_comments_post ON comments(post_id);
    """


def query_db(query, args=(), one=False):
    db = get_db()
    cur = db.execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv
