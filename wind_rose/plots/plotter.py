from dataclasses import dataclass, field

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure


@dataclass
class FontSizes:
    """Font sizes configuration for charts."""

    title: int = 20
    subtitle: int = 16
    axis_label: int = 14
    tick_label: int = 12
    bar_value: int = 10
    stats_text: int = 12
    legend: int = 12


@dataclass
class ChartConfig:
    """Chart configuration."""

    diagram_name: str = "Progress"
    measure: int = 10
    font_sizes: FontSizes = field(default_factory=FontSizes)


class Plotter:
    """Class for creating various visualizations of monthly metrics."""

    def __init__(self, config: ChartConfig | None = None):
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
        colors = plt.cm.Set2(np.linspace(0, 1, len(months_to_compare)))

        first_month: str = months_to_compare[0]
        categories: list[str] = list(months_data[first_month].keys())

        group_width: float = 0.8
        bar_width: float = group_width / len(months_to_compare)
        x = np.arange(len(categories))

        for idx, month in enumerate(months_to_compare):
            values: list[int] = list(months_data[month].values())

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
            # Calculate offset for label positioning (slightly outside the point)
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
                bbox=dict(
                    boxstyle="round,pad=0.3",
                    facecolor="white",
                    edgecolor="#2E86AB",
                    alpha=0.9,
                ),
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

        avg_value: np.floating = np.mean(values)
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
            bbox=dict(boxstyle="round,pad=0.5", facecolor="white", alpha=0.9),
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
        categories: list[str] = list(data[months[0]].keys())

        data_rows: list[list[int]] = []
        for month in months:
            month_data: dict[str, int] = data[month]
            values: list[int] = [month_data.get(cat, 0) for cat in categories]
            data_rows.append(values)

        data_matrix = np.array(data_rows)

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

        monthly_means = np.mean(data_matrix, axis=1)
        monthly_max = np.max(data_matrix, axis=1)
        monthly_min = np.min(data_matrix, axis=1)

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

    def save_figure(self, fig: Figure, filename: str, dpi: int = 300) -> None:
        """
        Save figure to file.

        Args:
            fig: Matplotlib Figure to save
            filename: Output filename
            dpi: Resolution in dots per inch
        """
        fig.savefig(filename, dpi=dpi, bbox_inches="tight")
        print(f"✅ Saved → {filename}")

    def show(self, fig: Figure) -> None:
        """
        Display the figure.

        Args:
            fig: Matplotlib Figure to display
        """
        plt.show()
