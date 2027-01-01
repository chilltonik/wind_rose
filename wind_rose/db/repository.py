from datetime import date
from typing import Any, cast

from sqlalchemy import CursorResult, Engine, delete, func, select
from sqlalchemy.orm import Session, sessionmaker

from wind_rose.constants import MONTH_TO_NUM
from wind_rose.db.models import LifeDirection, RatingRecord, YearlyGoal


def _to_dict(record: RatingRecord) -> dict[str, Any]:
    return {
        "id": record.id,
        "record_date": record.record_date,
        "year": record.year,
        "month": record.month,
        "month_num": record.month_num,
        "category": record.category,
        "value": record.value,
        "created_at": record.created_at,
    }


class BaseRepository[ModelT: RatingRecord]:
    """Shared CRUD operations for a per-category, per-month rating table.

    Subclasses set the `model` class attribute to pick the table.
    """

    model: type[ModelT]

    def __init__(self, engine: Engine) -> None:
        self.engine = engine
        self._session_factory: sessionmaker[Session] = sessionmaker(
            bind=engine
        )

    def save(
        self,
        month: str,
        category: str,
        value: int,
        year: int | None = None,
        record_date: date | None = None,
    ) -> int:
        """Save a single rating record. Returns the new row id."""
        year = year if year is not None else date.today().year
        record_date = record_date if record_date is not None else date.today()

        with self._session_factory() as session:
            record = self.model(
                record_date=record_date,
                year=year,
                month=month,
                month_num=MONTH_TO_NUM[month],
                category=category,
                value=value,
            )
            session.add(record)
            session.commit()
            return record.id

    def save_month(
        self,
        data: dict[str, int],
        month: str,
        year: int | None = None,
        record_date: date | None = None,
    ) -> int:
        """Save all category ratings for a month. Returns rows written."""
        year = year if year is not None else date.today().year
        record_date = record_date if record_date is not None else date.today()

        return self.save_snapshot({month: (record_date, data)}, year)

    def save_snapshot(
        self, months: dict[str, tuple[date, dict[str, int]]], year: int
    ) -> int:
        """Append a complete import in one transaction."""
        records = [
            self.model(
                record_date=record_date,
                year=year,
                month=month,
                month_num=MONTH_TO_NUM[month],
                category=category,
                value=value,
            )
            for month, (record_date, ratings) in months.items()
            for category, value in ratings.items()
        ]
        with self._session_factory.begin() as session:
            session.add_all(records)
        return len(records)

    def get_history(self, category: str) -> list[dict[str, Any]]:
        """Return all records for a category, most recent first."""
        with self._session_factory() as session:
            stmt = (
                select(self.model)
                .where(self.model.category == category)
                .order_by(
                    self.model.record_date.desc(),
                    self.model.created_at.desc(),
                    self.model.id.desc(),
                )
            )
            rows = session.execute(stmt).scalars().all()
            return [_to_dict(row) for row in rows]

    def get_latest(self, category: str) -> dict[str, Any] | None:
        """Return the most recent record for a category, if any."""
        with self._session_factory() as session:
            stmt = (
                select(self.model)
                .where(self.model.category == category)
                .order_by(
                    self.model.record_date.desc(),
                    self.model.created_at.desc(),
                    self.model.id.desc(),
                )
                .limit(1)
            )
            row = session.execute(stmt).scalars().first()
            return _to_dict(row) if row is not None else None

    def get_by_date(self, record_date: date) -> list[dict[str, Any]]:
        """Return all records saved on a specific record_date."""
        with self._session_factory() as session:
            stmt = select(self.model).where(
                self.model.record_date == record_date
            )
            rows = session.execute(stmt).scalars().all()
            return [_to_dict(row) for row in rows]

    def get_all_for_year(self, year: int) -> dict[str, dict[str, int]]:
        """Return {month: {category: value}} for a year, months in
        calendar order. When multiple records exist for the same
        (month, category), the most recently recorded one wins.
        """
        return self.get_all_for_years(year)[year]

    def get_all_for_years(
        self, *years: int
    ) -> dict[int, dict[str, dict[str, int]]]:
        """Read the latest monthly ratings for the requested years together."""
        with self._session_factory() as session:
            stmt = (
                select(self.model)
                .where(self.model.year.in_(years))
                .order_by(
                    self.model.month_num,
                    self.model.record_date,
                    self.model.created_at,
                    self.model.id,
                )
            )
            rows = session.execute(stmt).scalars().all()

        data: dict[int, dict[str, dict[str, int]]] = {
            year: {} for year in years
        }
        for row in rows:
            data[row.year].setdefault(row.month, {})[row.category] = row.value
        return data

    def get_available_months(self, year: int) -> list[str]:
        """Return distinct months with data for a year, in calendar order."""
        with self._session_factory() as session:
            stmt = (
                select(self.model.month)
                .where(self.model.year == year)
                .distinct()
                .order_by(self.model.month_num)
            )
            return list(session.execute(stmt).scalars().all())

    def count(self) -> int:
        """Return the total number of records in the table."""
        with self._session_factory() as session:
            stmt = select(func.count()).select_from(self.model)
            return session.execute(stmt).scalar_one()

    def clear_table(self) -> int:
        """Delete all records. Returns the number of rows deleted."""
        with self._session_factory() as session:
            result = cast(
                CursorResult[Any], session.execute(delete(self.model))
            )
            session.commit()
            return result.rowcount

    def close(self) -> None:
        self.engine.dispose()


class YearlyGoalsRepository(BaseRepository[YearlyGoal]):
    model = YearlyGoal


class LifeDirectionsRepository(BaseRepository[LifeDirection]):
    model = LifeDirection


REPOSITORIES: dict[str, type[BaseRepository[Any]]] = {
    "year_goals": YearlyGoalsRepository,
    "life_directions": LifeDirectionsRepository,
}
