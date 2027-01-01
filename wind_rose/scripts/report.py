"""Render the monthly and yearly reports for a rating series."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from wind_rose.config import DATASETS, load_dataset_config
from wind_rose.db import REPOSITORIES, get_engine, init_db
from wind_rose.helpers import parse_year
from wind_rose.params import DB_PATH
from wind_rose.tracker import LifeBalanceTracker


def select_dataset() -> str:
    names = tuple(reversed(DATASETS))
    print("Select config:")
    for number, name in enumerate(names, 1):
        print(f"  {number}. {name}")
    choice = input("Enter name or number: ").strip()
    if choice in names:
        return choice
    if choice in ("1", "2"):
        return names[int(choice) - 1]
    raise SystemExit(f"Invalid choice: {choice!r}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", choices=DATASETS)
    parser.add_argument("--year", type=parse_year, help="Year for year_goals")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    args = parser.parse_args()
    dataset = args.dataset or select_dataset()
    if args.year is not None and dataset == "life_directions":
        parser.error("set the life_directions year in its configuration")

    config = load_dataset_config(dataset)
    year = args.year if args.year is not None else config.year
    output_dir = Path(config.output_dir)
    if dataset == "year_goals":
        output_dir /= str(year)

    engine = get_engine(args.db)
    try:
        init_db(engine)
        tracker = LifeBalanceTracker(
            year, REPOSITORIES[dataset](engine), config
        )
        months = list(tracker.data)
        if not months:
            print(f"No ratings for {dataset} in {year}.")
            return

        output_dir.mkdir(parents=True, exist_ok=True)
        figures = {
            "current_month.png": tracker.plot_current_month(months[-1]),
            "month_comparison.png": tracker.plot_month_comparison(months),
            "yearly_summary.png": tracker.plot_yearly_summary(),
        }
        for filename, figure in figures.items():
            if figure is not None:
                figure.savefig(
                    output_dir / filename, dpi=150, bbox_inches="tight"
                )
                plt.close(figure)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
