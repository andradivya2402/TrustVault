
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from flask_login import (
    login_user, logout_user, login_required, current_user
)

from sqlalchemy import or_

from app.extensions import db
from app.models.user import User
from app.models.audit import AuditLog

auth = Blueprint("auth", __name__)


# -------------------------------------------------
# REGISTER
# -------------------------------------------------

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter(
            or_(
                User.email == email,
                User.username == username
            )
        ).first()

        if existing_user:
            flash("Username or email already exists.", "error")
            return redirect(url_for("auth.register"))

        try:

            user = User(
                username=username,
                email=email
            )

            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            flash(
                "Account created successfully! Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except Exception as error:

            db.session.rollback()

            print("REGISTRATION ERROR:", error)

            flash("Registration failed. Please try again.", "error")

    return render_template("register.html")


# -------------------------------------------------
# LOGIN
# -------------------------------------------------

@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            try:

                audit = AuditLog(
                    actor_id=user.id,
                    document_id=None,
                    action="LOGIN",
                    details="User logged in successfully"
                )

                db.session.add(audit)
                db.session.commit()

                login_user(user)

                flash("Login successful!", "success")

                return redirect(url_for("home"))

            except Exception as error:

                db.session.rollback()

                print("LOGIN AUDIT ERROR:", error)

                flash("Login failed. Please try again.", "error")

                return redirect(url_for("auth.login"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# -------------------------------------------------
# LOGOUT
# -------------------------------------------------

@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    try:

        db.session.add(AuditLog(
            actor_id=current_user.id,
            document_id=None,
            action="LOGOUT",
            details="User logged out successfully"
        ))

        db.session.commit()

        logout_user()

        flash("You have been logged out.", "success")

    except Exception as error:

        db.session.rollback()

        print("LOGOUT AUDIT ERROR:", error)

        flash("Logout failed. Please try again.", "error")

    return redirect(url_for("auth.login"))
