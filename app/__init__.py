
from flask import Flask
from dotenv import load_dotenv
import os


def create_app():
    load_dotenv()

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    @app.route("/")
    def home():
        return {
            "application": "TrustVault",
            "message": "TrustVault backend is running!",
            "status": "success"
        }

    return app
