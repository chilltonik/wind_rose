PYTHON := python3
ifeq ($(OS),Windows_NT)
	PYTHON := python
endif

.PHONY: sync sync_year sync_life plot plot_year plot_life wind_rose clear weeks

# Sync year goals into the database
sync_year:
	$(PYTHON) -m wind_rose.scripts.sync year_goals

# Sync life directions into the database
sync_life:
	$(PYTHON) -m wind_rose.scripts.sync life_directions

# Sync both datasets
sync: sync_year sync_life

# Render year goals chart
plot_year:
	$(PYTHON) main.py year_goals

# Render life directions chart
plot_life:
	$(PYTHON) main.py life_directions

# Render both charts
plot: plot_year plot_life

# Sync and render year goals
year_goals: sync_year plot_year

# Sync and render life directions
life_directions: sync_life plot_life

# Sync and render both
wind_rose: sync plot

# Wipe both tables (asks for confirmation)
clear:
	python -m wind_rose.scripts.clear

# Render the life-in-weeks grid
weeks:
	python week.py -t light
