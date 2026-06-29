import base64
import io

import pyotp
import qrcode
from flask import Blueprint, flash, redirect, render_template, session, url_for
from flask_login import current_user, login_required, login_user

from extensions import db
from forms.auth_forms import DisableTwoFactorForm, TwoFactorForm
from models.user import User

two_factor_bp = Blueprint("two_factor", __name__)


def _qr_code_data_uri(provisioning_uri: str) -> str:
    buffer = io.BytesIO()
    qrcode.make(provisioning_uri).save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


@two_factor_bp.route("/verify", methods=["GET", "POST"])
def verify():
    pending_id = session.get("pending_2fa_user_id")
    if not pending_id:
        return redirect(url_for("auth.login"))

    user = db.session.get(User, pending_id)
    if not user or not user.is_2fa_enabled:
        session.pop("pending_2fa_user_id", None)
        return redirect(url_for("auth.login"))

    form = TwoFactorForm()
    if form.validate_on_submit():
        totp = pyotp.TOTP(user.totp_secret)
        if totp.verify(form.token.data, valid_window=1):
            remember = session.pop("remember_me", False)
            session.pop("pending_2fa_user_id", None)
            login_user(user, remember=remember)
            flash("Two-factor authentication verified.", "success")
            return redirect(url_for("main.dashboard"))

        flash("Invalid authentication code. Try again.", "error")

    return render_template("verify_2fa.html", form=form)


@two_factor_bp.route("/setup", methods=["GET", "POST"])
@login_required
def setup():
    if current_user.is_2fa_enabled:
        flash("Two-factor authentication is already enabled.", "info")
        return redirect(url_for("main.dashboard"))

    form = TwoFactorForm()
    secret = session.get("pending_totp_secret")
    if not secret:
        secret = pyotp.random_base32()
        session["pending_totp_secret"] = secret

    totp = pyotp.TOTP(secret)
    provisioning_uri = totp.provisioning_uri(
        name=current_user.email,
        issuer_name="Secure Login System",
    )
    qr_uri = _qr_code_data_uri(provisioning_uri)

    if form.validate_on_submit():
        if totp.verify(form.token.data, valid_window=1):
            current_user.totp_secret = secret
            current_user.is_2fa_enabled = True
            db.session.commit()
            session.pop("pending_totp_secret", None)
            flash("Two-factor authentication enabled.", "success")
            return redirect(url_for("main.dashboard"))

        flash("Invalid code. Scan the QR code and enter a fresh code.", "error")

    return render_template(
        "setup_2fa.html",
        form=form,
        secret=secret,
        qr_uri=qr_uri,
    )


@two_factor_bp.route("/disable", methods=["POST"])
@login_required
def disable():
    form = DisableTwoFactorForm()
    if not form.validate_on_submit():
        flash("Could not disable 2FA. Check your inputs.", "error")
        return redirect(url_for("main.dashboard"))

    from extensions import bcrypt

    if not bcrypt.check_password_hash(current_user.password, form.password.data):
        flash("Incorrect password.", "error")
        return redirect(url_for("main.dashboard"))

    totp = pyotp.TOTP(current_user.totp_secret)
    if not totp.verify(form.token.data, valid_window=1):
        flash("Invalid authentication code.", "error")
        return redirect(url_for("main.dashboard"))

    current_user.totp_secret = None
    current_user.is_2fa_enabled = False
    db.session.commit()
    session.pop("pending_totp_secret", None)
    flash("Two-factor authentication disabled.", "info")
    return redirect(url_for("main.dashboard"))
