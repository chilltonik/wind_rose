from pathlib import Path

from sqlalchemy import URL, Engine, create_engine, inspect, text

from wind_rose.constants import MONTH_TO_NUM
from wind_rose.db.models import Base
from wind_rose.params import DB_PATH


def get_engine(db_path: str | Path = DB_PATH) -> Engine:
    """Create a SQLAlchemy engine for the wind_rose SQLite database."""
    return create_engine(URL.create("sqlite", database=str(db_path)))


def init_db(engine: Engine) -> None:
    """Create any missing tables and upgrade existing ones in place.

    `create_all` only creates tables that don't exist yet, so tables
    that predate the `month_num` column (e.g. an existing `yearly_goals`
    table) need a one-time backfill.
    """
    Base.metadata.create_all(engine)
    _ensure_month_num_column(engine)


def _ensure_month_num_column(engine: Engine) -> None:
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())

    for table in Base.metadata.tables.values():
        if table.name not in existing_tables:
            continue

        columns = {col["name"] for col in inspector.get_columns(table.name)}
        if "month_num" in columns:
            continue

        with engine.begin() as conn:
            conn.execute(
                text(f"ALTER TABLE {table.name} ADD COLUMN month_num INTEGER")
            )
            for month, num in MONTH_TO_NUM.items():
                conn.execute(
                    text(
                        f"UPDATE {table.name} "
                        "SET month_num = :num WHERE month = :month"
                    ),
                    {"num": num, "month": month},
                )
