"""Football team model."""

from __future__ import annotations

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin


class Team(TimestampMixin, Base):
    """Football club or national team."""

    __tablename__ = "teams"
    __table_args__ = (UniqueConstraint("external_id", "name", name="uq_teams_external_id_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[str | None] = mapped_column(String(128), index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    country: Mapped[str | None] = mapped_column(String(128))
