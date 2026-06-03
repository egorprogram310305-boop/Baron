"""Final match result model."""

from __future__ import annotations

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class Result(TimestampMixin, Base):
    """Stored final score used to settle predictions."""

    __tablename__ = "results"
    __table_args__ = (UniqueConstraint("match_id", name="uq_results_match_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("matches.id", ondelete="CASCADE"), index=True)
    home_score: Mapped[int] = mapped_column(nullable=False)
    away_score: Mapped[int] = mapped_column(nullable=False)

    match: Mapped["Match"] = relationship(back_populates="result")
