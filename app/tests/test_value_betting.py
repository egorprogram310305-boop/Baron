"""Tests for value-betting filters."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.analytics.value import MarketOdds, ValueBettingService
from app.models.enums import Market


def test_value_bet_created_when_edge_exceeds_threshold() -> None:
    """A candidate should be created when model probability beats implied probability by 5%."""
    now = datetime(2026, 6, 3, tzinfo=UTC)
    service = ValueBettingService(min_odds=1.5, max_odds=3.5, min_value_edge=0.05)

    bets = service.find_value_bets(
        starts_at=now + timedelta(hours=2),
        market_odds=[MarketOdds("Book", Market.HOME_WIN, 2.0)],
        model_probabilities={Market.HOME_WIN: 0.57},
        has_enough_statistics=True,
        now=now,
    )

    assert len(bets) == 1
    assert bets[0].implied_probability == 0.5
    assert round(bets[0].value_edge, 2) == 0.07


def test_value_bet_filters_short_time_to_kickoff_and_bad_odds() -> None:
    """Predictions should be suppressed near kickoff and outside odds limits."""
    now = datetime(2026, 6, 3, tzinfo=UTC)
    service = ValueBettingService(min_odds=1.5, max_odds=3.5, min_value_edge=0.05)

    too_late = service.find_value_bets(
        starts_at=now + timedelta(minutes=30),
        market_odds=[MarketOdds("Book", Market.HOME_WIN, 2.0)],
        model_probabilities={Market.HOME_WIN: 0.70},
        has_enough_statistics=True,
        now=now,
    )
    bad_price = service.find_value_bets(
        starts_at=now + timedelta(hours=3),
        market_odds=[MarketOdds("Book", Market.HOME_WIN, 4.0)],
        model_probabilities={Market.HOME_WIN: 0.70},
        has_enough_statistics=True,
        now=now,
    )

    assert too_late == []
    assert bad_price == []
