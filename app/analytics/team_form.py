"""Team form calculation utilities."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Venue(StrEnum):
    """Venue perspective for a team's historical match."""

    HOME = "home"
    AWAY = "away"


@dataclass(frozen=True, slots=True)
class TeamMatchStat:
    """Historical match row from one team's perspective."""

    goals_for: int
    goals_against: int
    venue: Venue
    won: bool
    lost: bool


@dataclass(frozen=True, slots=True)
class TeamForm:
    """Aggregated team form metrics used by the prediction model."""

    matches_count: int
    avg_goals_for: float
    avg_goals_against: float
    home_form: float
    away_form: float
    win_streak: int
    loss_streak: int

    @property
    def has_enough_data(self) -> bool:
        """Return True when at least five matches are available."""
        return self.matches_count >= 5


class TeamFormCalculator:
    """Calculate team-form features from recent match statistics."""

    def calculate(self, matches: list[TeamMatchStat], limit: int = 5) -> TeamForm:
        """Calculate averages, venue form and streaks for the latest matches."""
        recent_matches = matches[:limit]
        if not recent_matches:
            return TeamForm(0, 0.0, 0.0, 0.0, 0.0, 0, 0)

        avg_for = sum(match.goals_for for match in recent_matches) / len(recent_matches)
        avg_against = sum(match.goals_against for match in recent_matches) / len(recent_matches)
        home_form = self._venue_points_per_match(recent_matches, Venue.HOME)
        away_form = self._venue_points_per_match(recent_matches, Venue.AWAY)
        return TeamForm(
            matches_count=len(recent_matches),
            avg_goals_for=avg_for,
            avg_goals_against=avg_against,
            home_form=home_form,
            away_form=away_form,
            win_streak=self._streak(recent_matches, attr="won"),
            loss_streak=self._streak(recent_matches, attr="lost"),
        )

    @staticmethod
    def _venue_points_per_match(matches: list[TeamMatchStat], venue: Venue) -> float:
        """Calculate average points per match for a specific venue."""
        venue_matches = [match for match in matches if match.venue == venue]
        if not venue_matches:
            return 0.0
        points = 0
        for match in venue_matches:
            if match.won:
                points += 3
            elif not match.lost:
                points += 1
        return points / len(venue_matches)

    @staticmethod
    def _streak(matches: list[TeamMatchStat], attr: str) -> int:
        """Count the current streak for a boolean result attribute."""
        streak = 0
        for match in matches:
            if getattr(match, attr):
                streak += 1
            else:
                break
        return streak
