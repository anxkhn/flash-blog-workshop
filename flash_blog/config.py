"""Configuration settings for Flash-Blog."""

import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "flash_blog.db")
    POSTS_PER_PAGE = 10
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() == "true"
    MIN_PASSWORD_LENGTH = 8
    SITE_NAME = "Flash-Blog"
  
class TestConfig(Config):
    TESTING = True
    DATABASE_PATH = ":memory:"
    WTF_CSRF_ENABLED = False
