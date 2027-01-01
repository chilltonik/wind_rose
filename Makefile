UV ?= uv
WEEKS_FORMAT ?= png
WEEKS_SCALE ?= 1
# Let uv use the project environment even when another venv is active.
unexport VIRTUAL_ENV

RUN = $(UV) run --locked
SOURCES = main.py week.py wind_rose weeks tests
YEAR_FLAG = $(if $(YEAR),--year "$(YEAR)")
DB_FLAG = $(if $(DB),--db "$(DB)")

.PHONY: install uninstall check test lint type-check format format-check sync sync_year sync_life
.PHONY: plot plot_year plot_life compare year_goals life_directions wind_rose clear weeks

install:
	$(UV) sync --locked

uninstall:
	$(UV) run --no-project --isolated --no-python-downloads python "$(dir $(lastword $(MAKEFILE_LIST)))wind_rose/scripts/uninstall.py"

check: lint format-check type-check test

test:
	$(RUN) python -m pytest

lint:
	$(RUN) ruff check $(SOURCES)

type-check:
	$(RUN) mypy $(SOURCES)

format:
	$(RUN) ruff format $(SOURCES)

format-check:
	$(RUN) ruff format --check $(SOURCES)

sync_year:
	$(RUN) python -m wind_rose.scripts.sync year_goals $(YEAR_FLAG) $(DB_FLAG)

sync_life:
	$(RUN) python -m wind_rose.scripts.sync life_directions $(DB_FLAG)

sync:
	$(RUN) python -m wind_rose.scripts.sync $(YEAR_FLAG) $(DB_FLAG)

plot_year:
	$(RUN) python main.py year_goals $(YEAR_FLAG) $(DB_FLAG)

plot_life:
	$(RUN) python main.py life_directions $(DB_FLAG)

plot:
	$(MAKE) plot_year
	$(MAKE) plot_life

compare:
	$(RUN) python -m wind_rose.scripts.compare --from "$(FROM)" --to "$(TO)" $(DB_FLAG)

year_goals: sync_year
	$(MAKE) plot_year

life_directions: sync_life
	$(MAKE) plot_life

wind_rose: sync
	$(MAKE) plot

clear:
	$(RUN) python -m wind_rose.scripts.clear

weeks:
	$(RUN) python week.py -t light --format "$(WEEKS_FORMAT)" --scale "$(WEEKS_SCALE)"
