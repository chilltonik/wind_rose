from weeks.themes import DARK, LIGHT, Theme

YEARS = 100
WEEKS_PER_ROW = 52

THEMES: dict[str, Theme] = {"dark": DARK, "light": LIGHT}

pct_format = {
    "cell": 14,
    "pad_left": 34,
    "pad_bottom": 28,
    "pad_top": 110,
    "pad_right": 24,
}
