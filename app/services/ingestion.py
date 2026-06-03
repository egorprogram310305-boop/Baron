"""Data ingestion service for fixtures and odds."""

from __future__ import annotations

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.odds import Odds
from app.repositories.matches import MatchesRepository
from app.services.odds_api import OddsAPIClient


class IngestionService:
    """Persist upcoming fixtures and bookmaker odds from external providers."""

    def __init__(self, session: AsyncSession, odds_client: OddsAPIClient) -> None:
        self.session = session
        self.odds_client = odds_client
        self.matches = MatchesRepository(session)

    async def sync_fixtures_and_odds(self) -> int:
        """Fetch external fixtures, upsert matches and odds, and return match count."""
        fixtures = await self.odds_client.fetch_upcoming_fixtures()
        synced = 0
        for fixture in fixtures:
            league = await self.matches.get_or_create_league(
                external_id=fixture.league_external_id,
                name=fixture.league_name,
            )
            home_team = await self.matches.get_or_create_team(name=fixture.home_team)
            away_team = await self.matches.get_or_create_team(name=fixture.away_team)
            match = await self.matches.upsert_match(
                external_id=fixture.external_id,
                league=league,
                home_team=home_team,
                away_team=away_team,
                starts_at=fixture.starts_at,
            )
            for market_odds in fixture.odds:
                await self.matches.upsert_odds(
                    Odds(
                        match_id=match.id,
                        bookmaker=market_odds.bookmaker,
                        market=market_odds.market,
                        price=market_odds.price,
                        fetched_at=market_odds.fetched_at,
                    )
                )
            synced += 1
        await self.session.commit()
        logger.info("Synced {} fixtures from odds provider", synced)
        return synced
