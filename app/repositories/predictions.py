"""Prediction repository."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.enums import Market, PredictionStatus
from app.models.prediction import Prediction


class PredictionsRepository:
    """Data access for value betting predictions."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_if_missing(
        self,
        *,
        match_id: int,
        market: Market,
        bookmaker: str,
        odds: float,
        model_probability: float,
        implied_probability: float,
        value_edge: float,
    ) -> Prediction | None:
        """Create a prediction unless the same match-market already exists."""
        result = await self.session.execute(
            select(Prediction).where(Prediction.match_id == match_id, Prediction.market == market)
        )
        if result.scalar_one_or_none() is not None:
            return None
        prediction = Prediction(
            match_id=match_id,
            market=market,
            bookmaker=bookmaker,
            odds=odds,
            model_probability=model_probability,
            implied_probability=implied_probability,
            value_edge=value_edge,
        )
        self.session.add(prediction)
        await self.session.flush()
        return prediction

    async def list_unpublished(self, limit: int = 20) -> list[Prediction]:
        """Return unpublished pending predictions for Telegram delivery."""
        result = await self.session.execute(
            select(Prediction)
            .options(selectinload(Prediction.match))
            .where(Prediction.status == PredictionStatus.PENDING, Prediction.published_at.is_(None))
            .order_by(Prediction.value_edge.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_latest(self, limit: int = 10) -> list[Prediction]:
        """Return latest generated predictions."""
        result = await self.session.execute(
            select(Prediction)
            .options(selectinload(Prediction.match))
            .order_by(Prediction.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def mark_published(self, prediction: Prediction) -> None:
        """Mark a prediction as published to prevent duplicate publication."""
        prediction.published_at = datetime.now(UTC)
        await self.session.flush()
