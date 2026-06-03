"""Historical match statistics service."""

from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analytics.team_form import TeamMatchStat, Venue
from app.models.enums import MatchStatus
from app.models.match import Match


class HistoricalStatsService:
    """Load recent finished matches and convert them into team-perspective stats."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def recent_team_matches(self, team_id: int, limit: int = 5) -> list[TeamMatchStat]:
        """Return latest finished matches for a team from the team's perspective."""
        result = await self.session.execute(
            select(Match)
            .where(
                Match.status == MatchStatus.FINISHED,
                Match.home_score.is_not(None),
                Match.away_score.is_not(None),
                or_(Match.home_team_id == team_id, Match.away_team_id == team_id),
            )
            .order_by(Match.starts_at.desc())
            .limit(limit)
        )
        return [self._to_team_stat(match, team_id) for match in result.scalars().all()]

    @staticmethod
    def _to_team_stat(match: Match, team_id: int) -> TeamMatchStat:
        """Convert a finished match row into a team-specific statistic."""
        if match.home_score is None or match.away_score is None:
            msg = "Cannot build team stat from match without a final score"
            raise ValueError(msg)
        is_home = match.home_team_id == team_id
        goals_for = match.home_score if is_home else match.away_score
        goals_against = match.away_score if is_home else match.home_score
        return TeamMatchStat(
            goals_for=goals_for,
            goals_against=goals_against,
            venue=Venue.HOME if is_home else Venue.AWAY,
            won=goals_for > goals_against,
            lost=goals_for < goals_against,
        )
