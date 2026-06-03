"""Human-readable Telegram message formatting."""

from __future__ import annotations

from app.models.prediction import Prediction
from app.services.stats import PerformanceStats


def format_prediction(prediction: Prediction) -> str:
    """Format one prediction for Telegram users."""
    match = prediction.match
    kickoff = match.starts_at.strftime("%Y-%m-%d %H:%M UTC") if match else "unknown"
    return (
        "⚽️ Value-прогноз\n"
        f"Матч ID: {prediction.match_id}\n"
        f"Старт: {kickoff}\n"
        f"Рынок: {prediction.market.value}\n"
        f"Букмекер: {prediction.bookmaker}\n"
        f"Коэффициент: {prediction.odds:.2f}\n"
        f"Вероятность модели: {prediction.model_probability:.1%}\n"
        f"Implied probability: {prediction.implied_probability:.1%}\n"
        f"Value edge: {prediction.value_edge:.1%}"
    )


def format_stats(stats: PerformanceStats) -> str:
    """Format performance statistics for Telegram users."""
    return (
        "📊 Статистика прогнозов\n"
        f"Количество прогнозов: {stats.predictions_count}\n"
        f"Win rate: {stats.win_rate:.1%}\n"
        f"ROI: {stats.roi:.1%}\n"
        f"Прибыль: {stats.profit:.2f}\n"
        f"Убыток: {stats.loss:.2f}\n"
        f"Yield: {stats.yield_percent:.2f}%"
    )
