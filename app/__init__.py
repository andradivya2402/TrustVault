
import os

from flask import Flask
from dotenv import load_dotenv

from app.extensions import db, migrate, login_manager
from app.models.user import User
from app.routes.auth import auth
from app.routes.documents import documents
from flask_login import login_required, current_user
from flask import render_template


def create_app():

    load_dotenv()

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    database_url = os.getenv("DATABASE_URL")

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY is missing from .env")

    if not database_url:
        raise RuntimeError("DATABASE_URL is missing from .env")

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True
    }

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Register authentication routes
    app.register_blueprint(auth)
    app.register_blueprint(documents)

    # Load user from session
    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    # Home page
    @app.route("/")
    def home():
        return render_template(
           "dashboard.html",
           current_user=current_user
        )

    return app
