"""Sync the data/*.json rating files into the database.

Ongoing workflow: edit data/year_goals.json or data/life_directions.json
(add a new month, or correct an existing one), then run this script to
append the current file contents as a new snapshot in the database. Each
run inserts new rows for every month present in the file — records for a
given (month, category) accumulate as history, and readers (get_latest,
get_all_for_year) always resolve to the most recently recorded value.

Usage:
    python3 -m wind_rose.scripts.sync                 # both datasets
    python3 -m wind_rose.scripts.sync life_directions  # one dataset
"""

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

from wind_rose.config import load_chart_config
from wind_rose.db import REPOSITORIES, get_engine, init_db
from wind_rose.db.repository import BaseRepository
from wind_rose.helpers import get_last_day_of_month

DATASETS: dict[str, tuple[str, str]] = {
    "year_goals": ("data/year_goals.json", "config/year_goals.json"),
    "life_directions": (
        "data/life_directions.json",
        "config/life_directions.json",
    ),
}


def sync_dataset(name: str, repository: BaseRepository[Any]) -> None:
    data_path, config_path = DATASETS[name]
    config = load_chart_config(config_path)
    year = config.year

    with open(Path(data_path), "r", encoding="utf-8") as f:
        data: dict[str, dict[str, int]] = json.load(f)

    today = date.today()
    for month, categories in data.items():
        record_date = min(get_last_day_of_month(year, month), today)
        count = repository.save_month(
            categories, month, year=year, record_date=record_date
        )
        print(f"{name}/{month}: {count} records, record_date = {record_date}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sync data/*.json rating files into the database"
    )
    parser.add_argument(
        "dataset",
        nargs="?",
        choices=list(DATASETS),
        help="Dataset to sync (default: all)",
    )
    args = parser.parse_args()

    names = [args.dataset] if args.dataset else list(DATASETS)

    engine = get_engine()
    init_db(engine)

    for name in names:
        repository = REPOSITORIES[name](engine)
        sync_dataset(name, repository)
        repository.close()

    print("Sync completed!")


if __name__ == "__main__":
    main()
