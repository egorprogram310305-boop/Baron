"""Administrative application service."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.settings import SettingsRepository
from app.repositories.users import UsersRepository
from app.services.prediction import PredictionService


@dataclass(frozen=True, slots=True)
class AdminDashboard:
    """High-level admin panel counters."""

    users_count: int
    active_subscriptions_count: int


class AdminService:
    """Admin use cases exposed by FastAPI and Telegram admin commands."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users_repository = UsersRepository(session)
        self.settings_repository = SettingsRepository(session)

    async def dashboard(self) -> AdminDashboard:
        """Return current admin dashboard counters."""
        return AdminDashboard(
            users_count=await self.users_repository.count_users(),
            active_subscriptions_count=await self.users_repository.count_active_subscriptions(),
        )

    async def set_min_odds(self, value: float) -> None:
        """Update minimum acceptable bookmaker odds."""
        await self.settings_repository.set_value("min_odds", str(value), "Minimum odds filter")
        await self.session.commit()

    async def set_min_value_edge(self, value: float) -> None:
        """Update minimum value edge required for a prediction."""
        await self.settings_repository.set_value(
            "min_value_edge", str(value), "Minimum model-vs-implied probability edge"
        )
        await self.session.commit()

    async def run_manual_analysis(self, prediction_service: PredictionService) -> int:
        """Trigger prediction analysis manually."""
        return await prediction_service.analyze_upcoming_matches()
