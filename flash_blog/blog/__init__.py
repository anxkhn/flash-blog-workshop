"""Blog module for Flash-Blog."""

from flask import Blueprint

blog_bp = Blueprint("blog", __name__)

from flash_blog.blog import routes
