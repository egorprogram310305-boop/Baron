"""Prediction orchestration service."""

from __future__ import annotations

from datetime import UTC, datetime

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.analytics.poisson import PoissonModel
from app.analytics.team_form import TeamFormCalculator
from app.analytics.value import MarketOdds, ValueBettingService
from app.config.settings import Settings
from app.repositories.matches import MatchesRepository
from app.repositories.predictions import PredictionsRepository
from app.repositories.settings import SettingsRepository
from app.services.historical_stats import HistoricalStatsService


class PredictionService:
    """Generate value betting predictions from stored matches, odds and team stats."""

    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.matches_repository = MatchesRepository(session)
        self.predictions_repository = PredictionsRepository(session)
        self.settings_repository = SettingsRepository(session)
        self.stats_service = HistoricalStatsService(session)
        self.form_calculator = TeamFormCalculator()
        self.poisson_model = PoissonModel()

    async def analyze_upcoming_matches(self) -> int:
        """Analyze future matches and persist new value predictions."""
        min_odds = await self.settings_repository.get_float("min_odds", self.settings.min_odds)
        max_odds = await self.settings_repository.get_float("max_odds", self.settings.max_odds)
        min_value_edge = await self.settings_repository.get_float(
            "min_value_edge", self.settings.min_value_edge
        )
        value_service = ValueBettingService(min_odds, max_odds, min_value_edge)
        matches = await self.matches_repository.list_scheduled_matches_with_odds(datetime.now(UTC))
        created = 0

        for match in matches:
            home_stats = await self.stats_service.recent_team_matches(match.home_team_id)
            away_stats = await self.stats_service.recent_team_matches(match.away_team_id)
            home_form = self.form_calculator.calculate(home_stats)
            away_form = self.form_calculator.calculate(away_stats)
            has_enough_statistics = home_form.has_enough_data and away_form.has_enough_data
            expected_goals = self.poisson_model.expected_goals(home_form, away_form)
            probabilities = self.poisson_model.probabilities(expected_goals)
            market_odds = [
                MarketOdds(bookmaker=odds.bookmaker, market=odds.market, price=odds.price)
                for odds in match.odds
            ]
            candidates = value_service.find_value_bets(
                starts_at=match.starts_at,
                market_odds=market_odds,
                model_probabilities=probabilities,
                has_enough_statistics=has_enough_statistics,
            )
            for candidate in candidates:
                prediction = await self.predictions_repository.create_if_missing(
                    match_id=match.id,
                    market=candidate.market,
                    bookmaker=candidate.bookmaker,
                    odds=candidate.odds,
                    model_probability=candidate.model_probability,
                    implied_probability=candidate.implied_probability,
                    value_edge=candidate.value_edge,
                )
                if prediction is not None:
                    created += 1

        await self.session.commit()
        logger.info("Generated {} new predictions", created)
        return created
