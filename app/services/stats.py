"""Prediction settlement and performance statistics."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import Market, PredictionStatus
from app.models.prediction import Prediction
from app.models.result import Result


@dataclass(frozen=True, slots=True)
class PerformanceStats:
    """Aggregated betting performance metrics."""

    predictions_count: int
    win_rate: float
    roi: float
    profit: float
    loss: float
    yield_percent: float


class StatisticsService:
    """Settle predictions and calculate ROI/yield metrics."""

    def __init__(self, session: AsyncSession, unit_stake: float = 1.0) -> None:
        self.session = session
        self.unit_stake = unit_stake

    async def settle_finished_predictions(self) -> int:
        """Settle pending predictions where a final result is available."""
        result = await self.session.execute(
            select(Prediction, Result)
            .join(Result, Result.match_id == Prediction.match_id)
            .where(Prediction.status == PredictionStatus.PENDING)
        )
        settled = 0
        for prediction, final_result in result.all():
            prediction.status = (
                PredictionStatus.WON
                if self._is_winning_prediction(prediction.market, final_result)
                else PredictionStatus.LOST
            )
            settled += 1
        await self.session.commit()
        return settled

    async def calculate_performance(self) -> PerformanceStats:
        """Calculate count, win rate, ROI, profit, loss and yield for settled predictions."""
        result = await self.session.execute(
            select(Prediction).where(Prediction.status.in_([PredictionStatus.WON, PredictionStatus.LOST]))
        )
        predictions = list(result.scalars().all())
        return self.calculate_from_predictions(predictions, self.unit_stake)

    @staticmethod
    def calculate_from_predictions(
        predictions: list[Prediction], unit_stake: float = 1.0
    ) -> PerformanceStats:
        """Pure performance calculation for settled predictions."""
        count = len(predictions)
        if count == 0:
            return PerformanceStats(0, 0.0, 0.0, 0.0, 0.0, 0.0)

        wins = [prediction for prediction in predictions if prediction.status == PredictionStatus.WON]
        losses = [prediction for prediction in predictions if prediction.status == PredictionStatus.LOST]
        gross_profit = sum((prediction.odds - 1) * unit_stake for prediction in wins)
        gross_loss = len(losses) * unit_stake
        net_profit = gross_profit - gross_loss
        turnover = count * unit_stake
        roi = net_profit / turnover
        return PerformanceStats(
            predictions_count=count,
            win_rate=len(wins) / count,
            roi=roi,
            profit=gross_profit,
            loss=gross_loss,
            yield_percent=roi * 100,
        )

    @staticmethod
    def _is_winning_prediction(market: Market, result: Result) -> bool:
        """Return True if a prediction market won for the final score."""
        home = result.home_score
        away = result.away_score
        total = home + away
        return (
            (market == Market.HOME_WIN and home > away)
            or (market == Market.DRAW and home == away)
            or (market == Market.AWAY_WIN and away > home)
            or (market == Market.OVER_25 and total > 2.5)
            or (market == Market.UNDER_25 and total < 2.5)
            or (market == Market.BOTH_TEAMS_SCORE and home > 0 and away > 0)
            or (market == Market.HOME_OVER_15 and home > 1.5)
            or (market == Market.AWAY_OVER_15 and away > 1.5)
        )
