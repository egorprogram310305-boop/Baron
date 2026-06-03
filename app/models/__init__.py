"""ORM model import helpers."""

from app.models.enums import Market, MatchStatus, PredictionStatus


def import_all_models() -> None:
    """Import all ORM models so Alembic can discover SQLAlchemy metadata."""
    from app.models.league import League  # noqa: F401
    from app.models.match import Match  # noqa: F401
    from app.models.odds import Odds  # noqa: F401
    from app.models.prediction import Prediction  # noqa: F401
    from app.models.result import Result  # noqa: F401
    from app.models.setting import Setting  # noqa: F401
    from app.models.subscription import Subscription  # noqa: F401
    from app.models.team import Team  # noqa: F401
    from app.models.user import User  # noqa: F401


__all__ = ["Market", "MatchStatus", "PredictionStatus", "import_all_models"]
