"""Enregistrement centralisé des blueprints Flask."""

from __future__ import annotations

from flask import Flask


def register_blueprints(app: Flask) -> None:
    """Déclare tous les blueprints de l'application.

    Bonne pratique : centraliser l'enregistrement ici pour éviter de
    polluer `create_app` si l'application grossit.
    """

    from .controllers import home_bp, user_bp
    app.register_blueprint(home_bp)
    app.register_blueprint(user_bp, url_prefix="/users")
