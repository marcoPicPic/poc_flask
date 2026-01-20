"""Forms used by the user interface."""

from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional


class UserForm(FlaskForm):
    """Formulaire principal pour gérer les utilisateurs."""

    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    first_name = StringField("Prénom", validators=[DataRequired(), Length(max=100)])
    last_name = StringField("Nom", validators=[DataRequired(), Length(max=100)])
    locale = SelectField(
        "Langue",
        choices=[("fr", "Français"), ("en", "Anglais")],
        validators=[DataRequired()],
    )
    active = BooleanField("Actif", default=True)
    password = PasswordField(
        "Mot de passe",
        validators=[
            Optional(),
            Length(min=8, max=72, message="8 à 72 caractères."),
        ],
        description="8 à 72 caractères.",
    )
    submit = SubmitField("Enregistrer")

    def __init__(self, *args, require_password: bool = True, **kwargs):
        super().__init__(*args, **kwargs)
        if require_password:
            self.password.validators = [
                Length(min=8, max=72, message="8 à 72 caractères."),
                DataRequired(message="Mot de passe obligatoire."),
            ]
            self.password.description = "8 à 72 caractères."
        else:
            self.password.description = "Laisser vide pour conserver le mot de passe existant."


class UserFilterForm(FlaskForm):
    """Petite barre de filtre utilisée sur la liste."""

    query = StringField("Recherche", validators=[Optional(), Length(max=255)])
    locale = SelectField(
        "Langue",
        choices=[("", "Toutes"), ("fr", "Français"), ("en", "Anglais")],
        validators=[Optional()],
    )
    submit = SubmitField("Filtrer")
