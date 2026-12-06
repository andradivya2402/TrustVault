
from sqlalchemy import text
from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    try:
        result = db.session.execute(text("SELECT 1"))
        print("Database connection successful!")
        print("Test result:", result.scalar())

    except Exception as e:
        print("Database connection failed!")
        print("Error:", e)

    finally:
        db.session.remove()
