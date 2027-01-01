"""Render a grid of year-over-year monthly charts."""

from math import nan

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from wind_rose.comparison import MonthlyPairs, source_categories
from wind_rose.constants import MONTHS


def plot_year_comparison(
    comparison: MonthlyPairs, from_year: int, to_year: int
) -> Figure:
    figure, grid = plt.subplots(4, 2, figsize=(13, 10), layout="constrained")
    axes = list(grid.flat)
    figure.suptitle(f"Year goals · {from_year} vs {to_year}", fontsize=18)
    month_numbers = range(1, 13)

    for axis, (category, pairs) in zip(axes, comparison.items()):
        previous = [pairs.get(month, (nan, nan))[0] for month in MONTHS]
        current = [pairs.get(month, (nan, nan))[1] for month in MONTHS]
        axis.plot(month_numbers, previous, "o-", label=str(from_year))
        axis.plot(month_numbers, current, "s--", label=str(to_year))
        axis.set_title(category)
        axis.set_ylim(-0.3, 10.3)
        axis.set_yticks(range(0, 11, 2))
        axis.set_xticks(month_numbers, [month[:3] for month in MONTHS])
        axis.grid(axis="y", alpha=0.25)

        sources = source_categories(category, min(from_year, to_year))
        if sources != (category,):
            source_label = " + ".join(sources)
            if len(sources) > 1:
                source_label = f"({source_label}) / {len(sources)}"
            axis.set_xlabel(f"Historical source: {source_label}")
        if not pairs:
            axis.text(
                0.5,
                0.5,
                "No paired months",
                ha="center",
                transform=axis.transAxes,
            )

    handles, labels = axes[0].get_legend_handles_labels()
    axes[-1].set_axis_off()
    axes[-1].legend(handles, labels, loc="center", frameon=False)
    return figure
