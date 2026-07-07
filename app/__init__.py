import os

from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from config.settings import config_by_name

from .extensions import csrf, db, limiter, login_manager, mail


def create_app(config_name=None):
    app = Flask(__name__, instance_relative_config=True)
    selected_config = config_name or os.getenv("FLASK_CONFIG") or os.getenv("FLASK_ENV") or "development"
    app.config.from_object(config_by_name.get(selected_config, config_by_name["development"]))

    if app.config.get("TRUST_PROXY_HEADERS"):
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    limiter.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    from .models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    register_blueprints(app)
    register_cli(app)
    register_template_helpers(app)
    register_error_handlers(app)
    register_security_headers(app)
    bootstrap_database(app)

    return app


def register_blueprints(app):
    from .routes.admin import admin_bp
    from .routes.api import api_bp
    from .routes.auth import auth_bp
    from .routes.customer import customer_bp
    from .routes.enterprise import enterprise_bp
    from .routes.public import public_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(customer_bp, url_prefix="/account")
    app.register_blueprint(enterprise_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    csrf.exempt(api_bp)
    app.register_blueprint(api_bp, url_prefix="/api/v1")


def register_cli(app):
    from .seed import seed_database
    from .models import Bike

    @app.cli.command("init-db")
    def init_db():
        db.drop_all()
        db.create_all()
        seed_database(app)
        print("proinfinum Bikes database initialized.")

    @app.cli.command("bootstrap-db")
    def bootstrap_db():
        db.create_all()
        if Bike.query.first():
            print("proinfinum Bikes database already contains seed data.")
            return
        seed_database(app)
        print("proinfinum Bikes database bootstrapped.")


def bootstrap_database(app):
    if app.config.get("TESTING") or not app.config.get("AUTO_BOOTSTRAP_DATABASE"):
        return

    from .models import Bike
    from .seed import seed_database

    with app.app_context():
        db.create_all()
        if not Bike.query.first():
            seed_database(app)


def register_template_helpers(app):
    from .utils.seo import schema_org

    @app.context_processor
    def inject_globals():
        return {"schema_org": schema_org}


def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500


def register_security_headers(app):
    @app.after_request
    def set_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(self), camera=(), microphone=()"
        return response
