"""API module for Flash-Blog."""

from flask import Blueprint

api_bp = Blueprint("api", __name__)

from flash_blog.api import routes
