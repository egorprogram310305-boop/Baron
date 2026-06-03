"""Poisson-based football probability model."""

from __future__ import annotations

from dataclasses import dataclass
from math import exp, factorial

from app.analytics.team_form import TeamForm
from app.models.enums import Market


@dataclass(frozen=True, slots=True)
class ExpectedGoals:
    """Expected goals for home and away teams."""

    home: float
    away: float


class PoissonModel:
    """Estimate match-market probabilities with independent Poisson scores."""

    def __init__(self, max_goals: int = 10, min_lambda: float = 0.05) -> None:
        self.max_goals = max_goals
        self.min_lambda = min_lambda

    def expected_goals(self, home_form: TeamForm, away_form: TeamForm) -> ExpectedGoals:
        """Calculate simple attack-vs-defence expected goals for both teams."""
        home_lambda = (home_form.avg_goals_for + away_form.avg_goals_against) / 2
        away_lambda = (away_form.avg_goals_for + home_form.avg_goals_against) / 2
        return ExpectedGoals(home=max(home_lambda, self.min_lambda), away=max(away_lambda, self.min_lambda))

    def probabilities(self, expected_goals: ExpectedGoals) -> dict[Market, float]:
        """Return probabilities for supported 1X2 and goal markets."""
        score_matrix = self._score_matrix(expected_goals.home, expected_goals.away)
        home_win = draw = away_win = over_25 = under_25 = both_score = home_over_15 = away_over_15 = 0.0

        for home_goals, row in score_matrix.items():
            for away_goals, probability in row.items():
                if home_goals > away_goals:
                    home_win += probability
                elif home_goals == away_goals:
                    draw += probability
                else:
                    away_win += probability

                if home_goals + away_goals > 2.5:
                    over_25 += probability
                else:
                    under_25 += probability

                if home_goals > 0 and away_goals > 0:
                    both_score += probability
                if home_goals > 1.5:
                    home_over_15 += probability
                if away_goals > 1.5:
                    away_over_15 += probability

        return {
            Market.HOME_WIN: home_win,
            Market.DRAW: draw,
            Market.AWAY_WIN: away_win,
            Market.OVER_25: over_25,
            Market.UNDER_25: under_25,
            Market.BOTH_TEAMS_SCORE: both_score,
            Market.HOME_OVER_15: home_over_15,
            Market.AWAY_OVER_15: away_over_15,
        }

    def _score_matrix(self, home_lambda: float, away_lambda: float) -> dict[int, dict[int, float]]:
        """Build a score probability matrix up to `max_goals` for each side."""
        home_probs = [self._poisson_probability(goals, home_lambda) for goals in range(self.max_goals + 1)]
        away_probs = [self._poisson_probability(goals, away_lambda) for goals in range(self.max_goals + 1)]
        return {
            home_goals: {
                away_goals: home_prob * away_prob
                for away_goals, away_prob in enumerate(away_probs)
            }
            for home_goals, home_prob in enumerate(home_probs)
        }

    @staticmethod
    def _poisson_probability(goals: int, rate: float) -> float:
        """Return Poisson probability P(X=goals) for an expected goal rate."""
        return (rate**goals * exp(-rate)) / factorial(goals)
