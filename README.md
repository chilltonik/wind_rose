# Wind Rose

Personal tracking toolkit with two independent visualizers:

- **`wind_rose`** — life-balance tracker that reads monthly self-ratings from a SQLite database and renders radar charts, bar comparisons, and heatmap summaries.
- **`weeks`** — "life in weeks" grid that renders a 100×52 (years × weeks) chart highlighting the current week.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip setuptools
pip install -U -r requirenments.txt
```

Or use the provided script:

```bash
bash pip_install.sh
```

## Wind Rose (life-balance tracker)

### Data storage

Ratings are stored in a SQLite database (default `wind_rose.db`, path set via `wind_rose/params.py:DB_PATH`) via **SQLAlchemy** ORM models (`wind_rose/db/models.py`). Two tables share the same shape — one row per `(record_date, year, month, month_num, category)` with an integer `value`:

- `yearly_goals` — the `year_goals` config's categories
- `life_directions` — the `life_directions` config's categories

Access goes through a Repository per table, both built on a shared `BaseRepository` (`wind_rose/db/repository.py`) exposing `save`, `save_month`, `get_history`, `get_latest`, `get_by_date`, `get_all_for_year`, `get_available_months`, and `clear_table`. `get_all_for_year`/`get_available_months` always return months in calendar order (via the `month_num` column), and when multiple records exist for the same month/category, the most recently recorded one wins. `REPOSITORIES` (`wind_rose/db/repository.py`) maps a config name (`"year_goals"` / `"life_directions"`) to its repository class; `wind_rose/db/engine.py:init_db()` creates any missing tables and backfills `month_num` on tables that predate it.

### Recording new data

`data/year_goals.json` and `data/life_directions.json` are the working files for entering ratings — edit them (add a new month, or correct an existing one), then sync them into the database:

```bash
python3 -m wind_rose.scripts.sync                 # sync both datasets
python3 -m wind_rose.scripts.sync life_directions  # sync just one dataset
```

Each sync run inserts the JSON file's current contents as a new snapshot — this is an append-only history (like `git commit`), not an overwrite. Charts and `get_latest`/`get_all_for_year` always resolve to the most recently recorded value per `(month, category)`, so re-running the sync after editing only one month is safe; unedited months are simply re-recorded with the same values. Because of this, `data/*.json` are kept trimmed to just the current month — old months already live in the database and don't need to be re-synced on every run.

To wipe a table (e.g. before a clean re-sync):

```bash
python3 -m wind_rose.scripts.clear                 # wipe both tables
python3 -m wind_rose.scripts.clear year_goals       # wipe just one table
```

### Makefile shortcuts

```bash
make sync       # python3 -m wind_rose.scripts.sync
make plot       # render charts for both configs (year_goals + life_directions)
make wind_rose  # sync, then plot
make clear      # python3 -m wind_rose.scripts.clear (asks for confirmation)
make weeks      # python3 week.py
```

### Configuration

Chart appearance is configured via JSON files in `config/` (e.g. `config/year_goals.json`, `config/life_directions.json`):

```json
{
    "diagram_name": "Diagram name",
    "measure": 10,
    "year": 2026,
    "data_path": "data/features.json",
    "output_dir": "images/features",
    "font_sizes": {
        "title": 16,
        "subtitle": 14,
        "axis_label": 12,
        "tick_label": 16,
        "stats_text": 16,
        "bar_value": 14
    }
}
```

| Field | Description |
|---|---|
| `diagram_name` | Title shown on the radar chart |
| `measure` | Maximum score on the rating scale |
| `year` | Data year — also used to query the database |
| `data_path` | Legacy field, unused now that data comes from the database |
| `output_dir` | Directory where chart images are saved |
| `font_sizes` | Font sizes for titles, labels, and values |

### Usage

```bash
python3 main.py                # interactive config selection
python3 main.py life_directions
python3 main.py year_goals
python3 main.py year_goals |& tee logs/main.log
```

`main.py` opens `wind_rose.db`, picks the repository matching the selected config (`year_goals` → `yearly_goals` table, `life_directions` → `life_directions` table), loads all rows for `config.year`, and saves charts to `output_dir`:

- `current_month.png` — radar chart for the latest month
- `month_comparison.png` — grouped bar chart comparing selected months
- `yearly_summary.png` — heatmap and mean-value trend line

The current month and comparison month list are hardcoded in `main.py` — update them when running for a different period.

## Weeks (life-in-weeks grid)

Renders a 100-year × 52-week grid, coloring past/current/future weeks and drawing a header with progress stats.

```bash
python3 week.py                          # no week highlighted
python3 week.py --week 1211              # dark theme (default)
python3 week.py --week 1211 --theme light
python3 week.py --week 1211 -t light -o my_weeks.png
python3 week.py -t light |& tee logs/weeks.log
```

Options (`weeks/helpers.py:parse_arguments`):

| Flag | Description |
|---|---|
| `-w, --week` | Week number to highlight (1-based) |
| `-t, --theme` | `dark` (default) or `light` |
| `-o, --output` | Output PNG path (default `images/weeks_{theme}.png`) |
| `--no-show` | Save without opening the matplotlib window |

If `--week` is omitted, the current week is computed from the birth/reference date in `weeks/data.py:target` (`DD.MM.YYYY`).

## Development

Pre-commit hooks (ruff + mypy) are configured:

```bash
pre-commit install
pre-commit run --all-files
```
