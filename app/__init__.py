
import os

from flask import Flask, render_template, redirect, url_for
from dotenv import load_dotenv
from flask_login import login_required, current_user

from app.extensions import db, migrate, login_manager,csrf
from app.models.user import User
from app.routes.auth import auth
from app.routes.documents import documents


def create_app(test_config=None):
    load_dotenv()

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY is missing from .env")

    database_url = os.getenv("DATABASE_URL")

    if not database_url and not test_config:
        raise RuntimeError("DATABASE_URL is missing from .env")

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True
    }

    # Apply test configuration before initializing extensions
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    app.register_blueprint(auth)
    app.register_blueprint(documents)

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    @app.route("/")
    def home():
        if current_user.is_authenticated:
            return render_template(
                "dashboard.html",
                current_user=current_user
            )

        return redirect(url_for("auth.login"))
    return app