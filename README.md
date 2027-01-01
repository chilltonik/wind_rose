# Wind Rose

Track monthly ratings in SQLite and generate charts with Matplotlib. `year_goals` tracks annual goals, `life_directions` tracks a separate set of categories, and Weeks renders a 100 × 52 life calendar.

## Install on Windows or Linux

From the repository root, use Python 3.12 or later, `uv`, and GNU Make on your `PATH`.

```sh
make install
```

This runs `uv sync --locked` and creates the local `.venv`. Without Make, use the `uv` commands shown below. `make uninstall` removes only the repository's `.venv`. It leaves the database, local settings, input JSON, and charts in place.

## Move an existing database

Close applications using SQLite on the source machine before copying `wind_rose.db`. If SQLite sidecar files are still present, close the database cleanly or use SQLite's backup feature to get a self-contained copy. Place the copy in the repository root on the new machine. To check that the 2026 history is readable, run `make plot_year YEAR=2026`. The CLI accepts `--db PATH`, and the Make targets for syncing, plotting, and comparing accept `DB=PATH` to use a different file.

Local `config/`, `data/`, generated `images/`, and the SQLite file are ignored by Git. Copy any local settings or unsynced JSON you want to keep separately. Ratings already in SQLite are available without their original JSON files.

## Record monthly year goals

Create `data/2027/year_goals.json` when you have your first ratings. This example shows the expected shape and the exact category names. Use your own scores on the 0–10 scale.

```json
{
  "January": {
    "Finance_Work": 6,
    "Society_Partnership": 7,
    "Physical form": 8,
    "Culture": 6,
    "Trips": 4,
    "Education_Languages": 7,
    "Health": 8
  }
}
```

Use full English month names. Include only months and categories you have rated. Zero is a score, so omit entries with no rating.

```sh
make sync_year YEAR=2027
make plot_year YEAR=2027
make year_goals YEAR=2027          # import and render in one command
```

Without Make, use `uv run --locked python -m wind_rose.scripts.sync year_goals --year 2027` and `uv run --locked python main.py year_goals --year 2027`.

Imports append a snapshot. The latest rating for a given year, month, and category appears in charts. Keep just the months you want to add or correct in the working JSON. For 2026, the importer also accepts the existing `data/year_goals.json` path. `make plot_year` without `YEAR` uses the year from `config/year_goals.json`, with 2026 as the default when the configuration is missing.

Year goals charts go in `images/year_goals/<year>/` by default. The current month radar, month comparison, and yearly summary are saved as `current_month.png`, `month_comparison.png`, and `yearly_summary.png`. Set `diagram_name`, `output_dir`, or `font_sizes` in `config/year_goals.json` to customize the charts. The `output_dir` value is the parent of the year directories.

## Compare years

```sh
make compare FROM=2026 TO=2027
```

The PNG `images/year_goals/comparison_2026_2027.png` contains seven monthly plots on a 0–10 scale. Only months with scores for both years are plotted. If a year has no ratings or the two years have no comparable months, the command explains that and skips creating the PNG.

| Category from 2027 | Monthly source for 2026 |
| --- | --- |
| `Physical form`, `Culture`, `Trips`, `Health` | Same category |
| `Finance_Work` | `Finances` |
| `Society_Partnership` | Mean of `Society` and `Partnership` |
| `Education_Languages` | Mean of `Technology` and `Languages` |

Both component scores are required for a mean. Historical scores in SQLite are preserved. To specify a custom output file or run without Make, use `uv run --locked python -m wind_rose.scripts.compare --from 2026 --to 2027 --output comparisons/2026_2027.png`.

## Life directions and Weeks

`make sync_life` imports `data/life_directions.json`. `make plot_life` renders reports using `config/life_directions.json`. `make sync` and `make plot` run the corresponding operation for both series. `make wind_rose` imports both series and renders both reports. `make clear` prompts before deleting ratings from each table.

For the Weeks calendar, `make weeks` renders the light theme. Create `weeks/data.py` with a local `target = "01.01.2000"` using your reference date in `DD.MM.YYYY` format. The command below renders a specific week without a reference-date file or open window.

```sh
uv run --locked python week.py --week 100 --theme light --no-show
```

Use `--theme dark` or `--output PATH` to change the theme or file location. Set `PNG_SIZE` in `weeks/config.py` to choose the canvas dimensions. The calendar, header, and labels scale together to fit the canvas. Use `make weeks WEEKS_SCALE=2` or `--scale 2` to double the PNG resolution. The default filename gets a `_2x` suffix.

For an image you can resize without blurring the labels, use `make weeks WEEKS_FORMAT=svg` or pass an `.svg` output path. SVG preserves the proportions of the layout when the viewing area changes size.

## Development

```sh
make check                        # lint, formatting check, mypy, and pytest
make test                         # pytest with temporary SQLite fixtures
make lint                         # Ruff checks, including import order
make type-check                   # mypy
make format                       # Ruff formatter
```
