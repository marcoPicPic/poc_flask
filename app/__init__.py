"""Factory Flask : assemble l'application (extensions + blueprints + CLI)."""

from __future__ import annotations

import importlib
from pathlib import Path
from typing import Any, Type

from decouple import config as env_config
from dotenv import load_dotenv
from flask import Flask
from flask_wtf import CSRFProtect

from .blueprints import register_blueprints
from .config import BaseConfig
from .extensions import cache, db

# Charge les variables d'environnement depuis .env à la racine du projet.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Extension CSRF déclarée ici, initialisée dans create_app
csrf = CSRFProtect()


def create_app(config_object: str | Type[BaseConfig] | None = None) -> Flask:
    """Factory principale qui construit et retourne l'instance Flask.

    Étapes :
    1. Choix/chargement de la configuration (dev/test/prod).
    2. Initialisation des extensions (cache, DB, CSRF).
    3. Enregistrement des blueprints (routes).
    4. Enregistrement des helpers CLI et shell.
    """

    app = Flask(__name__, template_folder="templates", static_folder="static")

    # 1) Sélection et chargement de la config
    config_ref: Any = config_object or env_config(
        "FLASK_CONFIG", default="app.config.DevelopmentConfig"
    )
    if isinstance(config_ref, str):
        module_name, class_name = config_ref.rsplit(".", 1)
        module = importlib.import_module(module_name)
        config_cls = getattr(module, class_name)
        app.config.from_object(config_cls)
    else:
        app.config.from_object(config_ref)

    # 2) Initialisation des extensions
    cache.init_app(app)
    db.init_app(app)
    csrf.init_app(app)

    # 3) Enregistrement des blueprints (routes)
    register_blueprints(app)

    # 4) Enregistrement des helpers (CLI + shell)
    register_shellcontext(app)
    register_cli(app)

    return app


def register_shellcontext(app: Flask) -> None:
    """Expose des objets utiles dans `flask shell` (db, modèles...)."""

    from .models.user import User
    from .extensions import db as _db

    @app.shell_context_processor
    def _ctx() -> dict[str, Any]:
        return {"db": _db, "User": User}


def register_cli(app: Flask) -> None:
    """Enregistre les commandes CLI custom (ex: create-admin)."""

    from .commands.admin import register_admin_commands

    register_admin_commands(app)
