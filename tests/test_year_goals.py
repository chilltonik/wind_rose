import json
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from wind_rose.categories import YEAR_GOAL_CATEGORIES
from wind_rose.comparison import compare_months
from wind_rose.db import (
    LifeDirectionsRepository,
    YearlyGoalsRepository,
    get_engine,
    init_db,
)
from wind_rose.scripts.sync import sync_dataset


@pytest.fixture
def database(tmp_path: Path) -> Iterator[YearlyGoalsRepository]:
    engine = get_engine(tmp_path / "ratings.db")
    init_db(engine)
    try:
        yield YearlyGoalsRepository(engine)
    finally:
        engine.dispose()


def test_comparison_pairs_categories_and_calendar_months(
    database: YearlyGoalsRepository,
) -> None:
    old_ratings = {
        "Culture": 3,
        "Finances": 8,
        "Society": 5,
        "Partnership": 8,
        "Technology": 2,
        "Languages": 7,
        "Physical form": 6,
        "Trips": 9,
        "Health": 8,
    }
    database.save_month(old_ratings, "January", year=2026)
    database.save_month({"Culture": 5, "Technology": 9}, "March", year=2026)
    database.save_month(
        dict.fromkeys(YEAR_GOAL_CATEGORIES, 0), "January", year=2027
    )
    database.save_month({"Culture": 7}, "March", year=2027)
    database.save_month({"Education_Languages": 7}, "March", year=2027)
    database.save_month({"Culture": 9}, "February", year=2027)

    ratings = database.get_all_for_years(2026, 2027)
    pairs = compare_months(ratings, 2026, 2027)
    assert pairs == {
        "Finance_Work": {"January": (8, 0)},
        "Society_Partnership": {"January": (6.5, 0)},
        "Physical form": {"January": (6, 0)},
        "Culture": {"January": (3, 0), "March": (5, 7)},
        "Trips": {"January": (9, 0)},
        "Education_Languages": {"January": (4.5, 0)},
        "Health": {"January": (8, 0)},
    }
    assert list(pairs["Culture"]) == ["January", "March"]
    assert compare_months(ratings, 2027, 2026)["Finance_Work"] == {
        "January": (0, 8)
    }


def test_import_validates_entire_file_and_keeps_earlier_snapshots(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    database: YearlyGoalsRepository,
) -> None:
    monkeypatch.chdir(tmp_path)
    database.save_month({"Finances": 4}, "January", year=2026)
    path = Path("data/2027/year_goals.json")
    path.parent.mkdir(parents=True)
    path.write_text(
        json.dumps({"January": dict.fromkeys(YEAR_GOAL_CATEGORIES, 5)}),
        encoding="utf-8",
    )
    sync_dataset("year_goals", database, 2027)
    path.write_text(
        json.dumps({"January": {"Finance_Work": 0}}), encoding="utf-8"
    )
    sync_dataset("year_goals", database, 2027)
    path.write_text(
        json.dumps({"January": {"Finance_Work": 8}, "June": {"Finances": 1}}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown category"):
        sync_dataset("year_goals", database, 2027)

    assert database.get_all_for_year(2026) == {"January": {"Finances": 4}}
    assert database.get_all_for_year(2027) == {
        "January": {
            **dict.fromkeys(YEAR_GOAL_CATEGORIES, 5),
            "Finance_Work": 0,
        }
    }
    assert database.count() == 9


def test_comparison_cli_skips_empty_year_and_renders_png(
    tmp_path: Path, database: YearlyGoalsRepository
) -> None:
    database.save_month({"Culture": 5}, "January", year=2026)
    life_directions = LifeDirectionsRepository(database.engine)
    life_directions.save_month({"Culture": 10}, "January", year=2027)
    output = tmp_path / "comparison.png"
    command = [
        sys.executable,
        "-m",
        "wind_rose.scripts.compare",
        "--from",
        "2026",
        "--to",
        "2027",
        "--db",
        str(tmp_path / "ratings.db"),
        "--output",
        str(output),
    ]
    env = {**os.environ, "MPLBACKEND": "Agg"}
    result = subprocess.run(
        command, env=env, check=True, capture_output=True, text=True
    )
    assert "No year_goals ratings for 2027" in result.stdout
    assert not output.exists()

    database.save_month({"Culture": 0}, "January", year=2027)
    subprocess.run(
        command, env=env, check=True, capture_output=True, text=True
    )
    assert output.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
