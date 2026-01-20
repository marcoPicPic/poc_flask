"""Data-access layer for the User model."""

from __future__ import annotations

from typing import Iterable, Sequence

from sqlalchemy import select

from app.extensions import db
from app.models.user import User


class UserRepository:
    """Persists users and encapsulates database-specific logic."""

    def __init__(self) -> None:
        self.session = db.session

    def list(
        self, search: str | None = None, locale: str | None = None
    ) -> Sequence[User]:
        stmt = select(User).order_by(User.created_at.desc())
        if search:
            like = f"%{search.lower()}%"
            stmt = stmt.where(
                db.func.lower(User.email).like(like)
                | db.func.lower(User.first_name).like(like)
                | db.func.lower(User.last_name).like(like)
            )
        if locale:
            stmt = stmt.where(User.locale == locale)
        return self.session.execute(stmt).scalars().all()

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return self.session.execute(stmt).scalar_one_or_none()

    def save(self, user: User) -> User:
        self.session.add(user)
        self.session.commit()
        return user

    def delete(self, user: User) -> None:
        self.session.delete(user)
        self.session.commit()

    def bulk_insert(self, users: Iterable[User]) -> None:
        self.session.add_all(users)
        self.session.commit()
