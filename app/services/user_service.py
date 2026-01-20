"""Business logic related to the user domain."""

from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np
import pandas as pd
from app.extensions import cache
from app.models.user import User
from app.repositories.user_repository import UserRepository


class UserService:
    """Service layer orchestrating repositories and pandas helpers."""

    def __init__(self, repository: UserRepository | None = None) -> None:
        self.repository = repository or UserRepository()

    def list_users(
        self, search: str | None = None, locale: str | None = None
    ) -> Sequence[User]:
        return self.repository.list(search=search, locale=locale)

    def get(self, user_id: int) -> User | None:
        return self.repository.get(user_id)

    def create_user(self, data: dict[str, str]) -> User:
        if self.repository.get_by_email(data["email"]):
            raise ValueError("Un utilisateur avec cet email existe déjà.")
        if len(data.get("password", "")) > 72:
            raise ValueError("Le mot de passe ne peut pas dépasser 72 caractères.")

        user = User(
            email=data["email"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            locale=data.get("locale", "fr"),
            active=data.get("active", True),
        )
        user.set_password(data["password"])

        saved = self.repository.save(user)
        self._purge_cache()
        return saved

    def update_user(self, user: User, data: dict[str, str]) -> User:
        if (
            "email" in data
            and data["email"] != user.email
            and self.repository.get_by_email(data["email"])
        ):
            raise ValueError("Email déjà utilisé par un autre utilisateur.")
        if data.get("password") and len(data["password"]) > 72:
            raise ValueError("Le mot de passe ne peut pas dépasser 72 caractères.")

        for field in ("email", "first_name", "last_name", "locale", "active"):
            if field in data and data[field] is not None:
                setattr(user, field, data[field])

        if data.get("password"):
            user.set_password(data["password"])

        saved = self.repository.save(user)
        self._purge_cache()
        return saved

    def delete_user(self, user: User) -> None:
        self.repository.delete(user)
        self._purge_cache()

    def to_dataframe(self, users: Sequence[User]) -> pd.DataFrame:
        """Expose a pandas dataframe for exports or analytics."""

        if not users:
            return pd.DataFrame(
                columns=["id", "email", "first_name", "last_name", "active", "locale"]
            )

        rows = [
            {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "active": user.active,
                "locale": user.locale,
            }
            for user in users
        ]
        df = pd.DataFrame(rows)
        df["full_name"] = df["first_name"] + " " + df["last_name"]
        return df

    @cache.memoize(timeout=30)
    def statistics(self) -> dict[str, float | int]:
        """Return computed statistics (cached for 30 seconds)."""

        data = self.to_dataframe(self.repository.list())
        if data.empty:
            return {"total": 0, "actives": 0, "mean_name_length": 0.0}

        total = int(data["id"].count())
        actives = int(data[data["active"]].shape[0])
        mean_name_length = float(
            np.mean(data["full_name"].map(lambda value: len(value)))
        )

        return {
            "total": total,
            "actives": actives,
            "mean_name_length": round(mean_name_length, 2),
        }

    def bulk_create(self, entries: Iterable[dict[str, str]]) -> None:
        """Used by tests and fixtures."""

        users = []
        for payload in entries:
            user = User(
                email=payload["email"],
                first_name=payload.get("first_name", ""),
                last_name=payload.get("last_name", ""),
                locale=payload.get("locale", "fr"),
                active=payload.get("active", True),
            )
            user.set_password(payload.get("password", "password123"))
            users.append(user)

        self.repository.bulk_insert(users)
        self._purge_cache()

    def _purge_cache(self) -> None:
        cache.delete_memoized(self.statistics)
