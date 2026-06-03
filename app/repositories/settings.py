"""Settings repository."""

from __future__ import annotations

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.setting import Setting


class SettingsRepository:
    """Read and mutate admin-configurable settings."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_float(self, key: str, default: float) -> float:
        """Return a setting parsed as float, falling back to `default`."""
        setting = await self.session.get(Setting, key)
        return float(setting.value) if setting else default

    async def set_value(self, key: str, value: str, description: str | None = None) -> None:
        """Create or update a setting value."""
        stmt = insert(Setting).values(key=key, value=value, description=description)
        stmt = stmt.on_conflict_do_update(
            index_elements=[Setting.key],
            set_={"value": stmt.excluded.value, "description": stmt.excluded.description},
        )
        await self.session.execute(stmt)
