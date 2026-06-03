"""User repository."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.subscription import Subscription
from app.models.user import User


class UsersRepository:
    """Data access for Telegram users and subscriptions."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert_telegram_user(
        self,
        *,
        telegram_id: int,
        username: str | None,
        first_name: str | None,
        last_name: str | None,
        is_admin: bool,
    ) -> User:
        """Create a Telegram user if missing and update profile metadata."""
        result = await self.session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user is None:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                is_admin=is_admin,
            )
            self.session.add(user)
        else:
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
            user.is_admin = is_admin
        await self.session.flush()
        return user

    async def count_users(self) -> int:
        """Return total number of known users."""
        result = await self.session.execute(select(func.count(User.id)))
        return int(result.scalar_one())

    async def count_active_subscriptions(self) -> int:
        """Return number of currently active subscriptions."""
        now = datetime.now(UTC)
        result = await self.session.execute(
            select(func.count(Subscription.id)).where(
                Subscription.is_active.is_(True), Subscription.expires_at > now
            )
        )
        return int(result.scalar_one())

    async def list_active_users(self) -> list[User]:
        """Return active bot users for broadcasts."""
        result = await self.session.execute(select(User).where(User.is_active.is_(True)))
        return list(result.scalars().all())
