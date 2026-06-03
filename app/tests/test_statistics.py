"""Tests for betting performance statistics."""

from __future__ import annotations

import pytest

pytest.importorskip("sqlalchemy")

from app.models.enums import Market, PredictionStatus
from app.models.prediction import Prediction
from app.models.result import Result
from app.services.stats import StatisticsService


def test_calculate_performance_metrics() -> None:
    """Performance statistics should use unit-stake profit and loss."""
    predictions = [
        Prediction(match_id=1, market=Market.HOME_WIN, bookmaker="A", odds=2.0, model_probability=0.6, implied_probability=0.5, value_edge=0.1, status=PredictionStatus.WON),
        Prediction(match_id=2, market=Market.AWAY_WIN, bookmaker="A", odds=3.0, model_probability=0.4, implied_probability=0.33, value_edge=0.07, status=PredictionStatus.LOST),
    ]

    stats = StatisticsService.calculate_from_predictions(predictions, unit_stake=1.0)

    assert stats.predictions_count == 2
    assert stats.win_rate == 0.5
    assert stats.profit == 1.0
    assert stats.loss == 1.0
    assert stats.roi == 0.0
    assert stats.yield_percent == 0.0


def test_market_settlement_rules() -> None:
    """Settlement should correctly evaluate supported markets."""
    result = Result(match_id=1, home_score=2, away_score=1)

    assert StatisticsService._is_winning_prediction(Market.HOME_WIN, result) is True
    assert StatisticsService._is_winning_prediction(Market.BOTH_TEAMS_SCORE, result) is True
    assert StatisticsService._is_winning_prediction(Market.OVER_25, result) is True
    assert StatisticsService._is_winning_prediction(Market.UNDER_25, result) is False
