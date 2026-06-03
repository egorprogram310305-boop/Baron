"""Value betting prediction model."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin
from app.models.enums import Market, PredictionStatus


class Prediction(TimestampMixin, Base):
    """Betting recommendation generated from model-vs-market edge."""

    __tablename__ = "predictions"
    __table_args__ = (UniqueConstraint("match_id", "market", name="uq_predictions_match_market"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("matches.id", ondelete="CASCADE"), index=True)
    market: Mapped[Market] = mapped_column(Enum(Market, name="prediction_market"), nullable=False)
    bookmaker: Mapped[str] = mapped_column(String(128), nullable=False)
    odds: Mapped[float] = mapped_column(Float, nullable=False)
    model_probability: Mapped[float] = mapped_column(Float, nullable=False)
    implied_probability: Mapped[float] = mapped_column(Float, nullable=False)
    value_edge: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[PredictionStatus] = mapped_column(
        Enum(PredictionStatus, name="prediction_status"),
        default=PredictionStatus.PENDING,
        nullable=False,
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    match: Mapped["Match"] = relationship(back_populates="predictions")
