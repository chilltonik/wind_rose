"""Pair monthly year-goal ratings across the two category schemes."""

from statistics import mean

from wind_rose.categories import FIRST_NEW_CATEGORY_YEAR, HISTORICAL_COMPONENTS
from wind_rose.constants import MONTHS

MonthlyRatings = dict[str, dict[str, int]]
MonthlyPairs = dict[str, dict[str, tuple[float, float]]]


def source_categories(category: str, year: int) -> tuple[str, ...]:
    if year < FIRST_NEW_CATEGORY_YEAR:
        return HISTORICAL_COMPONENTS[category]
    return (category,)


def compare_months(
    ratings: dict[int, MonthlyRatings], from_year: int, to_year: int
) -> MonthlyPairs:
    """Keep a month only when both years have every required score."""
    previous, current = ratings[from_year], ratings[to_year]
    comparison: MonthlyPairs = {}
    for category in HISTORICAL_COMPONENTS:
        previous_sources = source_categories(category, from_year)
        current_sources = source_categories(category, to_year)
        pairs: dict[str, tuple[float, float]] = {}
        for month in MONTHS:
            before = previous.get(month, {})
            after = current.get(month, {})
            if all(key in before for key in previous_sources) and all(
                key in after for key in current_sources
            ):
                pairs[month] = (
                    mean(before[key] for key in previous_sources),
                    mean(after[key] for key in current_sources),
                )
        comparison[category] = pairs
    return comparison
