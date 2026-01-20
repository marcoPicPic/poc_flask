"""Reusable Flask extensions (déclarées sans les init_app)."""

from __future__ import annotations

from flask_caching import Cache
from flask_sqlalchemy import SQLAlchemy

cache = Cache()
db = SQLAlchemy()
