"""Year-goal categories and their historical equivalents."""

FIRST_NEW_CATEGORY_YEAR = 2027

HISTORICAL_COMPONENTS: dict[str, tuple[str, ...]] = {
    "Finance_Work": ("Finances",),
    "Society_Partnership": ("Society", "Partnership"),
    "Physical form": ("Physical form",),
    "Culture": ("Culture",),
    "Trips": ("Trips",),
    "Education_Languages": ("Technology", "Languages"),
    "Health": ("Health",),
}

YEAR_GOAL_CATEGORIES = tuple(HISTORICAL_COMPONENTS)
