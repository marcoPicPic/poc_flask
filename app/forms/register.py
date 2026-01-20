"""Custom registration form for Flask-User with required profile fields."""

from __future__ import annotations

try:
    from flask_user.forms import RegisterForm
except ImportError:  # pragma: no cover - legacy Flask-User versions
    from flask_user import RegisterForm  # type: ignore
from wtforms import StringField, SelectField
from wtforms.validators import DataRequired, Length, Email


class ExtendedRegisterForm(RegisterForm):
    """Augment default register form to require prénom/nom/langue."""

    first_name = StringField("Prénom", validators=[DataRequired(), Length(max=100)])
    last_name = StringField("Nom", validators=[DataRequired(), Length(max=100)])
    locale = SelectField(
        "Langue",
        choices=[("fr", "Français"), ("en", "Anglais")],
        validators=[DataRequired()],
        default="fr",
    )
    # Email/password fields come from base RegisterForm (email, password, retype_password)
