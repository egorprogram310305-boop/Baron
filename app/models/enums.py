"""Domain enumerations used by ORM and services."""

from __future__ import annotations

from enum import StrEnum


class MatchStatus(StrEnum):
    """Lifecycle statuses for a football match."""

    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"
    POSTPONED = "postponed"
    CANCELLED = "cancelled"


class PredictionStatus(StrEnum):
    """Settlement statuses for predictions."""

    PENDING = "pending"
    WON = "won"
    LOST = "lost"
    VOID = "void"


class Market(StrEnum):
    """Supported betting markets."""

    HOME_WIN = "P1"
    DRAW = "X"
    AWAY_WIN = "P2"
    OVER_25 = "TB_2_5"
    UNDER_25 = "TM_2_5"
    BOTH_TEAMS_SCORE = "BTTS"
    HOME_OVER_15 = "HOME_ITB_1_5"
    AWAY_OVER_15 = "AWAY_ITB_1_5"
