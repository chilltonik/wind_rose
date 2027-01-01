from math import isnan, nan
from statistics import mean

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from wind_rose.config import ChartConfig, FontSizes


class Plotter:
    """Class for creating various visualizations of monthly metrics."""

    def __init__(self, config: ChartConfig | None = None) -> None:
        """
        Initialize Plotter with configuration.

        Args:
            config: Chart configuration (uses defaults if None)
        """
        self.config = config or ChartConfig()

    def plot_comparison(
        self, months_data: dict[str, dict[str, int]], year: int | None = None
    ) -> Figure:
        """
        Build a grouped bar chart comparing several months.

        Args:
            months_data: Mapping of month names to their category-score pairs.
            year: The data year (used in the title).

        Returns:
            Matplotlib Figure with the comparison chart.
        """
        fs: FontSizes = self.config.font_sizes
        measure: int = self.config.measure
        months_to_compare: list[str] = list(months_data.keys())

        fig, ax = plt.subplots(figsize=(14, 8))
        colors = mpl.colormaps["Set2"](
            np.linspace(0, 1, len(months_to_compare))
        )

        categories = list(
            dict.fromkeys(
                category
                for ratings in months_data.values()
                for category in ratings
            )
        )

        group_width: float = 0.8
        bar_width: float = group_width / len(months_to_compare)
        x = np.arange(len(categories))

        for idx, month in enumerate(months_to_compare):
            values = [
                months_data[month].get(category, nan)
                for category in categories
            ]

            offset: float = (
                idx - len(months_to_compare) / 2
            ) * bar_width + bar_width / 2

            bars = ax.bar(
                x + offset,
                values,
                width=bar_width,
                label=month,
                color=colors[idx],
                alpha=0.8,
                edgecolor="black",
            )

            for bar, value in zip(bars, values):
                if isnan(value):
                    continue
                height = bar.get_height()
                stagger = 0.1 if idx % 2 == 0 else 0.5
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    height + stagger,
                    f"{value}",
                    ha="center",
                    va="bottom",
                    fontsize=fs.bar_value,
                    fontweight="bold",
                )

        ax.set_xlabel("Categories", fontsize=fs.axis_label)
        ax.set_ylabel("Values", fontsize=fs.axis_label)

        title: str = "Months comparison"
        if year:
            title += f" {year}"
        ax.set_title(title, fontsize=fs.title, pad=20)

        ax.set_xticks(x)
        ax.set_xticklabels(
            categories, rotation=45, ha="right", fontsize=fs.tick_label
        )
        ax.set_ylim(0, measure + 1.5)
        ax.axhline(
            y=measure, color="red", linestyle="--", alpha=0.3, label="Target"
        )
        ax.legend(loc="upper left", bbox_to_anchor=(1, 1))
        ax.grid(True, alpha=0.3, axis="y")

        plt.tight_layout()
        return fig

    def plot_radar(
        self,
        month_name: str,
        categories: dict[str, int],
        year: int | None = None,
    ) -> Figure:
        """
        Build a radar (polar) chart for a single month.

        Args:
            month_name: Name of the month.
            categories: Mapping of category names to scores.
            year: The data year (used in the title).

        Returns:
            Matplotlib Figure with the radar chart.
        """
        fs: FontSizes = self.config.font_sizes
        measure: int = self.config.measure
        names: list[str] = list(categories.keys())
        values: list[int] = list(categories.values())

        fig, ax = plt.subplots(
            figsize=(12, 10), subplot_kw={"projection": "polar"}
        )

        angles: list[float] = np.linspace(
            0, 2 * np.pi, len(names), endpoint=False
        ).tolist()
        angles += angles[:1]
        values_plot: list[int] = values + values[:1]

        ax.plot(
            angles,
            values_plot,
            "o-",
            linewidth=3,
            markersize=8,
            color="#2E86AB",
        )
        ax.fill(angles, values_plot, alpha=0.25, color="#2E86AB")

        # Add value labels next to each point
        for angle, value in zip(angles[:-1], values):
            # Position the label slightly outside the data point.
            offset = measure * 0.1
            label_radius = value + offset

            # Place text label at each data point
            ax.text(
                angle,
                label_radius,
                str(value),
                ha="center",
                va="center",
                fontsize=fs.tick_label - 2,
                bbox={
                    "boxstyle": "round,pad=0.3",
                    "facecolor": "white",
                    "edgecolor": "#2E86AB",
                    "alpha": 0.9,
                },
            )

        target_circle = np.linspace(0, 2 * np.pi, 100)
        ax.plot(
            target_circle,
            [measure] * 100,
            "--",
            color="red",
            alpha=0.3,
            linewidth=1,
        )

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(names, fontsize=fs.tick_label)
        ax.set_ylim(0, measure + 1)
        ax.grid(True, alpha=0.3)

        avg_value = mean(values)
        completion: float = sum(values) / (len(values) * measure) * 100

        stats_text: str = f"Mean: {avg_value:.1f}/{measure}\n"
        stats_text += f"Max: {max(values)}/{measure}\n"
        stats_text += f"Min: {min(values)}/{measure}\n"
        stats_text += f"Feeling: {completion:.1f}%"

        ax.text(
            0,
            0,
            stats_text,
            ha="center",
            va="center",
            fontsize=fs.stats_text,
            bbox={
                "boxstyle": "round,pad=0.5",
                "facecolor": "white",
                "alpha": 0.9,
            },
        )

        title: str = f"{self.config.diagram_name}\n{month_name}"
        if year:
            title += f" {year}"
        plt.title(title, fontsize=fs.title, pad=20)
        plt.tight_layout()

        return fig

    def plot_summary(
        self, data: dict[str, dict[str, int]], year: int | None = None
    ) -> Figure:
        """
        Build a yearly summary with a heatmap and mean-value trend line.

        Args:
            data: Mapping of month names to their category-score pairs.
            year: The data year (used in the title).

        Returns:
            Matplotlib Figure with the summary charts.
        """
        fs: FontSizes = self.config.font_sizes
        measure: int = self.config.measure
        months: list[str] = list(data.keys())
        categories = list(
            dict.fromkeys(
                category for ratings in data.values() for category in ratings
            )
        )
        data_matrix = np.array([
            [data[month].get(category, nan) for category in categories]
            for month in months
        ])

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12))

        im = ax1.imshow(
            data_matrix.T, aspect="auto", cmap="YlGnBu", vmin=0, vmax=measure
        )

        ax1.set_xticks(range(len(months)))
        ax1.set_xticklabels(months, rotation=45, ha="right")
        ax1.set_yticks(range(len(categories)))
        ax1.set_yticklabels(categories)
        ax1.set_title(
            f"Progress heatmap for {year}", fontsize=fs.subtitle, pad=20
        )

        for i in range(len(months)):
            for j in range(len(categories)):
                value = data_matrix[i, j]
                if isnan(value):
                    continue
                color: str = "white" if value > 6 else "black"
                ax1.text(
                    i,
                    j,
                    str(int(value)),
                    ha="center",
                    va="center",
                    color=color,
                    fontweight="bold",
                )

        plt.colorbar(im, ax=ax1, label="Values")

        monthly_means = np.nanmean(data_matrix, axis=1)
        monthly_max = np.nanmax(data_matrix, axis=1)
        monthly_min = np.nanmin(data_matrix, axis=1)

        ax2.plot(
            months,
            monthly_means,
            "o-",
            linewidth=2,
            markersize=8,
            label="Mean",
            color="blue",
        )
        ax2.fill_between(
            months, monthly_min, monthly_max, alpha=0.2, color="blue"
        )

        ax2.set_xlabel("Month", fontsize=fs.axis_label)
        ax2.set_ylabel("Value", fontsize=fs.axis_label)
        ax2.set_title(
            "Mean values dynamics by months", fontsize=fs.subtitle, pad=20
        )
        ax2.set_ylim(0, measure + 1)
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.tick_params(axis="x", rotation=45)

        plt.tight_layout()
        return fig
