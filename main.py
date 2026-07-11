import argparse
import os

from matplotlib.figure import Figure

from wind_rose import (
    REPOSITORIES,
    ChartConfig,
    LifeBalanceTracker,
    get_engine,
    init_db,
    load_chart_config,
)

CONFIGS: dict[str, str] = {
    "life_directions": "config/life_directions.json",
    "year_goals": "config/year_goals.json",
}


def select_config() -> tuple[str, str]:
    names = list(CONFIGS)
    print("Select config:")
    for i, name in enumerate(names, 1):
        print(f"  {i}. {name}")
    choice = input("Enter name or number: ").strip()
    if choice in CONFIGS:
        return choice, CONFIGS[choice]
    try:
        name = names[int(choice) - 1]
        return name, CONFIGS[name]
    except (ValueError, IndexError):
        raise SystemExit(f"Invalid choice: {choice!r}")


def parse_config_path() -> tuple[str, str]:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "config",
        nargs="?",
        choices=list(CONFIGS),
        help="Config name: " + " | ".join(CONFIGS),
    )
    args = parser.parse_args()
    if args.config:
        return args.config, CONFIGS[args.config]
    return select_config()


def main() -> None:
    config_name, config_path = parse_config_path()
    config: ChartConfig = load_chart_config(config_path)

    engine = get_engine()
    init_db(engine)
    repository = REPOSITORIES[config_name](engine)

    tracker: LifeBalanceTracker = LifeBalanceTracker(
        year=config.year, repository=repository, config=config
    )

    os.makedirs(config.output_dir, exist_ok=True)

    available_months = tracker.get_available_months()
    current_month = available_months[-1] if available_months else None

    figures: dict[str, Figure | None] = {
        "current_month.png": (
            tracker.plot_current_month(current_month)
            if current_month
            else None
        ),
        "month_comparison.png": tracker.plot_month_comparison(
            available_months
        ),
        "yearly_summary.png": tracker.plot_yearly_summary(),
    }

    for filename, fig in figures.items():
        if fig:
            fig.savefig(
                os.path.join(config.output_dir, filename),
                dpi=150,
                bbox_inches="tight",
            )

    tracker.close()


# python3 main.py |& tee logs/main.log
if __name__ == "__main__":
    main()
