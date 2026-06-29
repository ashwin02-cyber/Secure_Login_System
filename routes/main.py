from flask import Blueprint, render_template
from flask_login import current_user, login_required

from forms.auth_forms import DisableTwoFactorForm

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        user=current_user,
        disable_form=DisableTwoFactorForm(),
    )
