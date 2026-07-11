.PHONY: sync plot wind_rose clear weeks

# Sync data/*.json into the database
sync:
	python3 -m wind_rose.scripts.sync

# Render charts for both configs
plot:
	python3 main.py year_goals
	python3 main.py life_directions

# Sync then render
wind_rose: sync plot

# Wipe both tables (asks for confirmation)
clear:
	python3 -m wind_rose.scripts.clear

# Render the life-in-weeks grid
weeks:
	python3 week.py -t light
