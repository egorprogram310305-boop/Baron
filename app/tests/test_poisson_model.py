"""Tests for Poisson probability calculations."""

from __future__ import annotations

from app.analytics.poisson import ExpectedGoals, PoissonModel
from app.models.enums import Market


def test_poisson_probabilities_are_reasonable_and_complete() -> None:
    """The model should return every supported market with valid probabilities."""
    model = PoissonModel(max_goals=12)

    probabilities = model.probabilities(ExpectedGoals(home=1.6, away=1.1))

    assert set(probabilities) == {
        Market.HOME_WIN,
        Market.DRAW,
        Market.AWAY_WIN,
        Market.OVER_25,
        Market.UNDER_25,
        Market.BOTH_TEAMS_SCORE,
        Market.HOME_OVER_15,
        Market.AWAY_OVER_15,
    }
    assert all(0 <= probability <= 1 for probability in probabilities.values())
    assert probabilities[Market.HOME_WIN] > probabilities[Market.AWAY_WIN]
    assert abs(
        probabilities[Market.HOME_WIN]
        + probabilities[Market.DRAW]
        + probabilities[Market.AWAY_WIN]
        - 1
    ) < 0.01
