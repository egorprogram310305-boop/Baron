"""Integration with The Odds API."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import httpx
from loguru import logger
from pydantic import BaseModel, Field, ValidationError

from app.models.enums import Market


class OddsOutcomeSchema(BaseModel):
    """Raw bookmaker outcome from The Odds API."""

    name: str
    price: float
    point: float | None = None


class OddsMarketSchema(BaseModel):
    """Raw bookmaker market from The Odds API."""

    key: str
    outcomes: list[OddsOutcomeSchema]


class BookmakerSchema(BaseModel):
    """Raw bookmaker payload from The Odds API."""

    key: str
    title: str
    markets: list[OddsMarketSchema]


class OddsEventSchema(BaseModel):
    """Raw event payload from The Odds API."""

    id: str
    sport_key: str
    sport_title: str
    commence_time: datetime
    home_team: str
    away_team: str
    bookmakers: list[BookmakerSchema] = Field(default_factory=list)


@dataclass(frozen=True, slots=True)
class ParsedOdds:
    """Normalized bookmaker price for a supported market."""

    bookmaker: str
    market: Market
    price: float
    fetched_at: datetime


@dataclass(frozen=True, slots=True)
class ParsedFixture:
    """Normalized fixture returned by the external odds provider."""

    external_id: str
    league_external_id: str
    league_name: str
    starts_at: datetime
    home_team: str
    away_team: str
    odds: list[ParsedOdds]


class OddsAPIClient:
    """Async client for fetching future football matches and bookmaker odds."""

    def __init__(self, api_key: str, base_url: str, sport_key: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.sport_key = sport_key

    async def fetch_upcoming_fixtures(self) -> list[ParsedFixture]:
        """Fetch upcoming fixtures with odds and normalize supported markets."""
        if not self.api_key:
            logger.warning("ODDS_API_KEY is empty; skipping external odds fetch")
            return []

        url = f"{self.base_url}/sports/{self.sport_key}/odds"
        params = {
            "apiKey": self.api_key,
            "regions": "eu,uk,us",
            "markets": "h2h,totals,btts",
            "oddsFormat": "decimal",
            "dateFormat": "iso",
        }
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.exception("Failed to fetch odds from external API: {}", exc)
            return []

        return self._parse_events(response.json())

    def _parse_events(self, payload: Any) -> list[ParsedFixture]:
        """Validate and normalize external API payload."""
        fixtures: list[ParsedFixture] = []
        for raw_event in payload if isinstance(payload, list) else []:
            try:
                event = OddsEventSchema.model_validate(raw_event)
            except ValidationError as exc:
                logger.warning("Skipping invalid odds event payload: {}", exc)
                continue

            fetched_at = datetime.now(UTC)
            fixtures.append(
                ParsedFixture(
                    external_id=event.id,
                    league_external_id=event.sport_key,
                    league_name=event.sport_title,
                    starts_at=event.commence_time,
                    home_team=event.home_team,
                    away_team=event.away_team,
                    odds=self._parse_odds(event, fetched_at),
                )
            )
        return fixtures

    def _parse_odds(self, event: OddsEventSchema, fetched_at: datetime) -> list[ParsedOdds]:
        """Translate raw bookmaker markets into internal market names."""
        parsed: list[ParsedOdds] = []
        for bookmaker in event.bookmakers:
            for market in bookmaker.markets:
                for outcome in market.outcomes:
                    internal_market = self._map_market(market.key, outcome, event)
                    if internal_market is None:
                        continue
                    parsed.append(
                        ParsedOdds(
                            bookmaker=bookmaker.title,
                            market=internal_market,
                            price=outcome.price,
                            fetched_at=fetched_at,
                        )
                    )
        return parsed

    @staticmethod
    def _map_market(
        market_key: str, outcome: OddsOutcomeSchema, event: OddsEventSchema
    ) -> Market | None:
        """Map Odds API markets to the domain markets used by the model."""
        if market_key == "h2h":
            if outcome.name == event.home_team:
                return Market.HOME_WIN
            if outcome.name == event.away_team:
                return Market.AWAY_WIN
            if outcome.name.lower() == "draw":
                return Market.DRAW
        if market_key == "totals" and outcome.point == 2.5:
            if outcome.name.lower() == "over":
                return Market.OVER_25
            if outcome.name.lower() == "under":
                return Market.UNDER_25
        if market_key == "btts" and outcome.name.lower() in {"yes", "y"}:
            return Market.BOTH_TEAMS_SCORE
        return None
