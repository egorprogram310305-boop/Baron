"""Value betting selection and filtering logic."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.models.enums import Market


@dataclass(frozen=True, slots=True)
class MarketOdds:
    """Bookmaker price for a market."""

    bookmaker: str
    market: Market
    price: float


@dataclass(frozen=True, slots=True)
class ValueBet:
    """Value bet candidate created when model edge beats threshold."""

    bookmaker: str
    market: Market
    odds: float
    model_probability: float
    implied_probability: float
    value_edge: float


class ValueBettingService:
    """Find value bets while applying operational publication filters."""

    def __init__(self, min_odds: float, max_odds: float, min_value_edge: float) -> None:
        self.min_odds = min_odds
        self.max_odds = max_odds
        self.min_value_edge = min_value_edge

    def find_value_bets(
        self,
        *,
        starts_at: datetime,
        market_odds: list[MarketOdds],
        model_probabilities: dict[Market, float],
        has_enough_statistics: bool,
        now: datetime | None = None,
    ) -> list[ValueBet]:
        """Return filtered value-bet candidates for one match."""
        now = now or datetime.now(UTC)
        if not self._can_publish(starts_at, has_enough_statistics, now):
            return []

        candidates: list[ValueBet] = []
        for odds in market_odds:
            model_probability = model_probabilities.get(odds.market)
            if model_probability is None or not self._odds_in_range(odds.price):
                continue

            implied_probability = 1 / odds.price
            value_edge = model_probability - implied_probability
            if value_edge > self.min_value_edge:
                candidates.append(
                    ValueBet(
                        bookmaker=odds.bookmaker,
                        market=odds.market,
                        odds=odds.price,
                        model_probability=model_probability,
                        implied_probability=implied_probability,
                        value_edge=value_edge,
                    )
                )

        return sorted(candidates, key=lambda candidate: candidate.value_edge, reverse=True)

    def _can_publish(self, starts_at: datetime, has_enough_statistics: bool, now: datetime) -> bool:
        """Apply time-to-kickoff and data-quality filters."""
        kickoff = starts_at if starts_at.tzinfo else starts_at.replace(tzinfo=UTC)
        current_time = now if now.tzinfo else now.replace(tzinfo=UTC)
        return has_enough_statistics and kickoff - current_time >= timedelta(minutes=60)

    def _odds_in_range(self, price: float) -> bool:
        """Return True when bookmaker odds pass configured min/max filters."""
        return self.min_odds <= price <= self.max_odds
