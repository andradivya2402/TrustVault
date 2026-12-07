
from app import create_app
from app.extensions import db
from app.models.user import User

app = create_app()

with app.app_context():

    try:
        users = User.query.all()

        print("Database connection successful!")
        print("Total users:", len(users))

        for user in users:
            print("User ID:", user.id)
            print("Username:", user.username)
            print("Email:", user.email)
            print("Password hash exists:", bool(user.password_hash))

            print(
                "Password stored as hash:",
                user.password_hash.startswith(("scrypt:", "pbkdf2:"))
            )

    except Exception as error:
        print("Database error:", error)
        db.session.rollback()

    finally:
        db.session.remove()
