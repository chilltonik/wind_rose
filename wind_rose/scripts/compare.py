"""Compare two years of year-goal ratings using matched calendar months."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from wind_rose.comparison import compare_months
from wind_rose.config import load_dataset_config
from wind_rose.db import YearlyGoalsRepository, get_engine, init_db
from wind_rose.helpers import parse_year
from wind_rose.params import DB_PATH
from wind_rose.plots.year_comparison import plot_year_comparison


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--from", dest="from_year", type=parse_year, required=True
    )
    parser.add_argument("--to", dest="to_year", type=parse_year, required=True)
    parser.add_argument("--db", type=Path, default=Path(DB_PATH))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    from_year, to_year = args.from_year, args.to_year
    if from_year == to_year:
        parser.error("provide two different years")
    if not args.db.is_file():
        parser.exit(1, f"Database file not found: {args.db}\n")

    engine = get_engine(args.db)
    try:
        init_db(engine)
        ratings = YearlyGoalsRepository(engine).get_all_for_years(
            from_year, to_year
        )
    finally:
        engine.dispose()

    empty_years = [str(year) for year, data in ratings.items() if not data]
    if empty_years:
        print(
            f"No year_goals ratings for {', '.join(empty_years)}. "
            "No report created."
        )
        return
    comparison = compare_months(ratings, from_year, to_year)
    if not any(comparison.values()):
        print(
            f"No comparable months for {from_year} and {to_year}. "
            "No report created."
        )
        return

    config = load_dataset_config("year_goals")
    output = args.output or (
        Path(config.output_dir) / f"comparison_{from_year}_{to_year}.png"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    figure = plot_year_comparison(comparison, from_year, to_year)
    try:
        figure.savefig(output, dpi=150, format="png")
    finally:
        plt.close(figure)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
