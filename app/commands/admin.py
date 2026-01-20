"""Commandes CLI liées aux utilisateurs/admins."""

from __future__ import annotations

import click
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models.user import User


def register_admin_commands(app) -> None:
    """Enregistre la commande create-admin sur l'instance Flask."""

    @app.cli.command("create-admin")
    @click.argument("email")
    @click.argument("password")
    @click.option("--first-name", default="Admin", help="Prénom de l'administrateur.")
    @click.option("--last-name", default="User", help="Nom de l'administrateur.")
    def create_admin(
        email: str, password: str, first_name: str, last_name: str
    ) -> None:
        """Crée un compte admin minimal pour le POC."""

        if User.query.filter_by(email=email).first():
            click.echo("Un utilisateur avec cet email existe déjà.")
            return

        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            active=True,
            password=generate_password_hash(password),
        )
        db.session.add(user)
        db.session.commit()
        click.echo(f"Administrateur {email} créé avec succès.")
