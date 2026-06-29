from flask import Blueprint, flash, redirect, render_template, session, url_for
from flask_login import current_user, login_user, logout_user

from extensions import bcrypt, db
from forms.auth_forms import LoginForm, RegistrationForm
from models.user import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = RegistrationForm()
    if form.validate_on_submit():
        hashed = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
        user = User(
            username=form.username.data,
            email=form.email.data.lower(),
            password=hashed,
        )
        db.session.add(user)
        db.session.commit()
        flash("Account created. You can sign in now.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(
            db.select(User).filter_by(username=form.username.data)
        )
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            if user.is_2fa_enabled:
                session["pending_2fa_user_id"] = user.id
                session["remember_me"] = form.remember.data
                return redirect(url_for("two_factor.verify"))

            login_user(user, remember=form.remember.data)
            flash("Welcome back!", "success")
            next_page = session.pop("next", None)
            return redirect(next_page or url_for("main.dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("login.html", form=form)


@auth_bp.route("/logout")
def logout():
    session.pop("pending_2fa_user_id", None)
    session.pop("remember_me", None)
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("main.index"))
