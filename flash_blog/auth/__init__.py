"""Authentication module for Flash-Blog."""

from flask import Blueprint

auth_bp = Blueprint("auth", __name__)

from flash_blog.auth import routes
