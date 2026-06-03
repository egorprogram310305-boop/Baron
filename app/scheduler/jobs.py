"""APScheduler jobs for ingestion, analysis and settlement."""

from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from loguru import logger

from app.config.settings import Settings, get_settings
from app.database.session import async_session_factory
from app.services.ingestion import IngestionService
from app.services.odds_api import OddsAPIClient
from app.services.prediction import PredictionService
from app.services.stats import StatisticsService


async def run_ingestion_and_analysis(settings: Settings | None = None) -> None:
    """Fetch fixtures/odds, analyze them and settle finished predictions."""
    settings = settings or get_settings()
    async with async_session_factory() as session:
        odds_client = OddsAPIClient(
            api_key=settings.odds_api_key,
            base_url=settings.odds_api_base_url,
            sport_key=settings.odds_api_sport_key,
        )
        await IngestionService(session, odds_client).sync_fixtures_and_odds()
        await PredictionService(session, settings).analyze_upcoming_matches()
        await StatisticsService(session, settings.stats_unit_stake).settle_finished_predictions()


def create_scheduler(settings: Settings | None = None) -> AsyncIOScheduler:
    """Create a scheduler that runs the core pipeline every configured interval."""
    settings = settings or get_settings()
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        run_ingestion_and_analysis,
        trigger="interval",
        minutes=settings.analysis_interval_minutes,
        args=[settings],
        id="ingestion-analysis-settlement",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    logger.info("Scheduler configured with {} minute interval", settings.analysis_interval_minutes)
    return scheduler
