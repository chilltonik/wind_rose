"""Clear rating tables.

Usage:
    python3 -m wind_rose.scripts.clear                 # both tables (asks to confirm each)
    python3 -m wind_rose.scripts.clear year_goals       # one table
    python3 -m wind_rose.scripts.clear --yes            # skip the confirmation prompt
"""

import argparse

from wind_rose.db import REPOSITORIES, get_engine, init_db


def main() -> None:
    parser = argparse.ArgumentParser(description="Clear rating tables")
    parser.add_argument(
        "dataset",
        nargs="?",
        choices=list(REPOSITORIES),
        help="Table to clear (default: all)",
    )
    parser.add_argument(
        "-y", "--yes", action="store_true", help="Skip the confirmation prompt"
    )
    args = parser.parse_args()

    names = [args.dataset] if args.dataset else list(REPOSITORIES)

    engine = get_engine()
    init_db(engine)

    for name in names:
        repository = REPOSITORIES[name](engine)
        count = repository.count()

        if count == 0:
            print(f"{name}: Already empty")
            repository.close()
            continue

        if not args.yes:
            answer = (
                input(f"Really delete {count} records from {name}? [y/N] ")
                .strip()
                .lower()
            )
            if answer != "y":
                print(f"{name}: cancelled")
                repository.close()
                continue

        deleted = repository.clear_table()
        print(f"{name}: deleted {deleted} records")
        repository.close()


if __name__ == "__main__":
    main()
