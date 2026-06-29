import re

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from extensions import db
from models.user import User

USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_]{3,50}$")
PASSWORD_PATTERN = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,128}$"
)


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Username is required."),
            Length(min=3, max=50, message="Username must be 3–50 characters."),
        ],
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Email is required."),
            Email(message="Enter a valid email address."),
            Length(max=120),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required."),
            Length(min=8, max=128, message="Password must be 8–128 characters."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(message="Please confirm your password."),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    submit = SubmitField("Create Account")

    def validate_username(self, field):
        if not USERNAME_PATTERN.match(field.data):
            raise ValidationError(
                "Username may only contain letters, numbers, and underscores."
            )
        existing = db.session.scalar(
            db.select(User).filter_by(username=field.data)
        )
        if existing:
            raise ValidationError("That username is already taken.")

    def validate_email(self, field):
        existing = db.session.scalar(
            db.select(User).filter_by(email=field.data.lower())
        )
        if existing:
            raise ValidationError("That email is already registered.")

    def validate_password(self, field):
        if not PASSWORD_PATTERN.match(field.data):
            raise ValidationError(
                "Password must include uppercase, lowercase, and a number."
            )


class LoginForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[DataRequired(message="Username is required.")],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required.")],
    )
    remember = BooleanField("Remember me")
    submit = SubmitField("Sign In")


class TwoFactorForm(FlaskForm):
    token = StringField(
        "Authentication Code",
        validators=[
            DataRequired(message="Enter the 6-digit code from your app."),
            Length(min=6, max=6, message="Code must be exactly 6 digits."),
        ],
    )
    submit = SubmitField("Verify")

    def validate_token(self, field):
        if not field.data.isdigit():
            raise ValidationError("Code must contain only digits.")


class DisableTwoFactorForm(FlaskForm):
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required.")],
    )
    token = StringField(
        "Authentication Code",
        validators=[
            DataRequired(message="Enter your current 6-digit code."),
            Length(min=6, max=6, message="Code must be exactly 6 digits."),
        ],
    )
    submit = SubmitField("Disable 2FA")
