"""Authentication routes for Flash-Blog."""

import hashlib

from flask import current_app, flash, redirect, render_template, request, session, url_for

from flash_blog.auth import auth_bp
from flash_blog.database import get_db, query_db


def hash_password(password):
    """Hash a password using SHA-256.

    Args:
        password: The plain text password to hash.

    Returns:
        A hexadecimal string representation of the hashed password.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hash):
    """Verify a password against a stored hash.

    Args:
        password: The plain text password to verify.
        hash: The stored hash to compare against.

    Returns:
        True if the password matches the hash, False otherwise.
    """
    return hash_password(password) == hash


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required", "error")
            return render_template("auth/register.html")

        if len(password) < current_app.config["MIN_PASSWORD_LENGTH"]:
            flash(f"Password must be at least {current_app.config['MIN_PASSWORD_LENGTH']} characters", "error")
            return render_template("auth/register.html")

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, hash_password(password)),
            )
            db.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("auth.login"))
        except db.IntegrityError:
            flash("Username or email already exists", "error")
            return render_template("auth/register.html")

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("auth/login.html")

        user = query_db(
            "SELECT * FROM users WHERE username = ?",
            (username,),
            one=True,
        )

        if user and verify_password(password, user["password_hash"]):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("blog.index"))

        flash("Invalid username or password", "error")
        return render_template("auth/login.html")

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out", "success")
    return redirect(url_for("blog.index"))


@auth_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        flash("Please log in to view your profile", "error")
        return redirect(url_for("auth.login"))

    user = query_db(
        "SELECT * FROM users WHERE id = ?",
        (session["user_id"],),
        one=True,
    )

    if request.method == "POST":
        bio = request.form.get("bio", "")
        db = get_db()
        db.execute(
            "UPDATE users SET bio = ? WHERE id = ?",
            (bio, session["user_id"]),
        )
        db.commit()
        flash("Profile updated", "success")
        return redirect(url_for("auth.profile"))

    return render_template("auth/profile.html", user=user)
