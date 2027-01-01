"""Append a snapshot of the monthly ratings from a local JSON file."""

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

from wind_rose.categories import FIRST_NEW_CATEGORY_YEAR, YEAR_GOAL_CATEGORIES
from wind_rose.config import DATASETS, load_dataset_config
from wind_rose.constants import MONTH_TO_NUM
from wind_rose.db import REPOSITORIES, BaseRepository, get_engine, init_db
from wind_rose.helpers import get_last_day_of_month, parse_year
from wind_rose.params import DB_PATH


def sync_dataset(
    name: str, repository: BaseRepository[Any], year: int | None = None
) -> None:
    config = load_dataset_config(name)
    year = year if year is not None else config.year
    legacy_path = Path("data") / f"{name}.json"
    path = legacy_path
    uses_new_categories = (
        name == "year_goals" and year >= FIRST_NEW_CATEGORY_YEAR
    )
    if name == "year_goals":
        year_path = Path("data") / str(year) / "year_goals.json"
        if year != FIRST_NEW_CATEGORY_YEAR - 1 or year_path.exists():
            path = year_path

    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{path}: expected an object with monthly ratings")

    if uses_new_categories and config.measure != 10:
        raise ValueError("Year goals for 2027 onward use a 0–10 scale")

    today = date.today()
    months: dict[str, tuple[date, dict[str, int]]] = {}
    for month, ratings in data.items():
        if month not in MONTH_TO_NUM or not isinstance(ratings, dict):
            raise ValueError(f"{path}: invalid month or ratings for {month!r}")
        for category, value in ratings.items():
            if type(value) is not int:
                raise ValueError(
                    f"{path}: {month}/{category} must be an integer"
                )
            if uses_new_categories:
                if category not in YEAR_GOAL_CATEGORIES:
                    raise ValueError(f"{path}: unknown category {category!r}")
                if not 0 <= value <= 10:
                    raise ValueError(
                        f"{path}: {month}/{category} must be 0–10"
                    )
        record_date = min(get_last_day_of_month(year, month), today)
        months[month] = (record_date, ratings)

    count = repository.save_snapshot(months, year)
    print(f"{name} {year}: appended {count} ratings from {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", choices=DATASETS)
    parser.add_argument("--year", type=parse_year, help="Year for year_goals")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    args = parser.parse_args()
    if args.year is not None and args.dataset == "life_directions":
        parser.error("set the life_directions year in its configuration")

    engine = get_engine(args.db)
    try:
        init_db(engine)
        for name in (args.dataset,) if args.dataset else DATASETS:
            year = args.year if name == "year_goals" else None
            sync_dataset(name, REPOSITORIES[name](engine), year)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
