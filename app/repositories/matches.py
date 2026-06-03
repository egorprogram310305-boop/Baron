"""Match and odds repositories."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.enums import MatchStatus
from app.models.league import League
from app.models.match import Match
from app.models.odds import Odds
from app.models.team import Team


class MatchesRepository:
    """Data access for leagues, teams, matches and bookmaker odds."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_or_create_league(self, external_id: str, name: str, country: str | None = None) -> League:
        """Return an existing league or create it."""
        result = await self.session.execute(select(League).where(League.external_id == external_id))
        league = result.scalar_one_or_none()
        if league is None:
            league = League(external_id=external_id, name=name, country=country)
            self.session.add(league)
            await self.session.flush()
        return league

    async def get_or_create_team(self, name: str, external_id: str | None = None) -> Team:
        """Return an existing team by name or create it."""
        result = await self.session.execute(select(Team).where(Team.name == name))
        team = result.scalar_one_or_none()
        if team is None:
            team = Team(name=name, external_id=external_id)
            self.session.add(team)
            await self.session.flush()
        return team

    async def upsert_match(
        self,
        *,
        external_id: str,
        league: League,
        home_team: Team,
        away_team: Team,
        starts_at: datetime,
    ) -> Match:
        """Create or update a match while protecting against duplicates."""
        result = await self.session.execute(select(Match).where(Match.external_id == external_id))
        match = result.scalar_one_or_none()
        if match is None:
            match = Match(
                external_id=external_id,
                league_id=league.id,
                home_team_id=home_team.id,
                away_team_id=away_team.id,
                starts_at=starts_at,
                status=MatchStatus.SCHEDULED,
            )
            self.session.add(match)
        else:
            match.starts_at = starts_at
            match.league_id = league.id
            match.home_team_id = home_team.id
            match.away_team_id = away_team.id
        await self.session.flush()
        return match

    async def upsert_odds(self, odds: Odds) -> Odds:
        """Create or update a bookmaker market price for a match."""
        result = await self.session.execute(
            select(Odds).where(
                Odds.match_id == odds.match_id,
                Odds.bookmaker == odds.bookmaker,
                Odds.market == odds.market,
            )
        )
        existing = result.scalar_one_or_none()
        if existing is None:
            self.session.add(odds)
            await self.session.flush()
            return odds
        existing.price = odds.price
        existing.fetched_at = odds.fetched_at
        await self.session.flush()
        return existing

    async def list_scheduled_matches_with_odds(self, since: datetime) -> list[Match]:
        """Return future scheduled matches with odds eagerly loaded."""
        result = await self.session.execute(
            select(Match)
            .options(selectinload(Match.odds), selectinload(Match.home_team), selectinload(Match.away_team))
            .where(Match.status == MatchStatus.SCHEDULED, Match.starts_at >= since)
            .order_by(Match.starts_at)
        )
        return list(result.scalars().all())
