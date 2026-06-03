"""Tests for team-form feature engineering."""

from __future__ import annotations

from app.analytics.team_form import TeamFormCalculator, TeamMatchStat, Venue


def test_team_form_calculates_averages_and_streaks() -> None:
    """Recent five matches should produce averages, venue form and streaks."""
    matches = [
        TeamMatchStat(2, 0, Venue.HOME, won=True, lost=False),
        TeamMatchStat(1, 0, Venue.AWAY, won=True, lost=False),
        TeamMatchStat(3, 1, Venue.HOME, won=True, lost=False),
        TeamMatchStat(0, 2, Venue.AWAY, won=False, lost=True),
        TeamMatchStat(1, 1, Venue.HOME, won=False, lost=False),
        TeamMatchStat(5, 0, Venue.HOME, won=True, lost=False),
    ]

    form = TeamFormCalculator().calculate(matches)

    assert form.matches_count == 5
    assert form.has_enough_data is True
    assert form.avg_goals_for == 1.4
    assert form.avg_goals_against == 0.8
    assert form.home_form == 7 / 3
    assert form.away_form == 1.5
    assert form.win_streak == 3
    assert form.loss_streak == 0
