from datetime import date, datetime

from sqlalchemy import Date, DateTime, Index, Integer, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for all wind_rose ORM models."""


class RatingRecord(Base):
    """Shared columns for a per-category, per-month rating table."""

    __abstract__ = True

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    record_date: Mapped[date] = mapped_column(Date, nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    month: Mapped[str] = mapped_column(String, nullable=False)
    month_num: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )


class YearlyGoal(RatingRecord):
    """Monthly ratings for the year-goals categories."""

    __tablename__ = "yearly_goals"
    __table_args__ = (
        Index("idx_yearly_goals_date", "record_date"),
        Index("idx_yearly_goals_category", "category"),
    )


class LifeDirection(RatingRecord):
    """Monthly ratings for the life-directions categories."""

    __tablename__ = "life_directions"
    __table_args__ = (
        Index("idx_life_directions_date", "record_date"),
        Index("idx_life_directions_category", "category"),
    )
