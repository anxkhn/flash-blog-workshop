"""Flash-Blog: A lightweight micro-blogging engine using Flask and HTMX."""

from flask import Flask

from flash_blog.config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    from flash_blog.database import init_db

    init_db(app)

    from flash_blog.api.routes import api_bp
    from flash_blog.auth.routes import auth_bp
    from flash_blog.blog.routes import blog_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(blog_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.errorhandler(404)
    def not_found(error):
        return {"error": "Not found"}, 404

    @app.errorhandler(500)
    def internal_error(error):
        return {"error": "Internal server error"}, 500

    return app
