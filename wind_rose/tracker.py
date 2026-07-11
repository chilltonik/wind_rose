import logging
from typing import Any

from matplotlib.figure import Figure

from wind_rose.config import ChartConfig, load_chart_config
from wind_rose.db import BaseRepository
from wind_rose.plots import Plotter


class LifeBalanceTracker:
    """Life balance tracker with yearly goal visualizations.

    Loads monthly rating data from a repository and produces charts:
    radar diagram, month-to-month comparison, and yearly summary.
    """

    def __init__(
        self,
        year: int,
        repository: BaseRepository[Any],
        config: ChartConfig | None = None,
    ) -> None:
        self.year: int = year
        self.config: ChartConfig = config or load_chart_config()
        self.repository: BaseRepository[Any] = repository

        self.data: dict[str, dict[str, int]] = self.load_data()

        self.plotter: Plotter = Plotter()

    def load_data(self) -> dict[str, dict[str, int]]:
        """Load rating data from the database for the current year.

        Returns:
            Mapping of month names to category-score pairs, in
            calendar order.
        """
        try:
            data = self.repository.get_all_for_year(self.year)
            logging.info("Data loaded from database for year %s", self.year)
            return data
        except Exception as e:
            logging.error("Error during loading from database: %s", e)
            return {}

    def get_available_months(self, year: int | None = None) -> list[str]:
        """Return a list of months with data for the given or current year.

        Args:
            year: Year to query. Uses the current year if None.

        Returns:
            List of month name strings, in calendar order.
        """
        target_year = year if year is not None else self.year

        try:
            return self.repository.get_available_months(target_year)
        except Exception as e:
            logging.error("Error getting available months: %s", e)
            return []

    def plot_current_month(self, month_name: str) -> Figure | None:
        """Build a radar (polar) chart for a single month.

        Args:
            month_name: Name of the month as it appears in the data file.

        Returns:
            Matplotlib Figure or None if the month is not found.
        """
        if month_name not in self.data:
            logging.warning("Data for %s is not found", month_name)
            return None

        return self.plotter.plot_radar(
            month_name=month_name,
            categories=self.data[month_name],
            year=self.year,
        )

    def plot_month_comparison(
        self, months_to_compare: list[str]
    ) -> Figure | None:
        """Build a grouped bar chart comparing several months.

        Args:
            months_to_compare: List of month names to include.

        Returns:
            Matplotlib Figure or None if any month is missing.
        """
        if not months_to_compare:
            logging.warning("No months to compare")
            return None

        missing_months: list[str] = [
            m for m in months_to_compare if m not in self.data
        ]
        if missing_months:
            logging.warning("Data for months is not found: %s", missing_months)
            return None

        months_data = {m: self.data[m] for m in months_to_compare}
        return self.plotter.plot_comparison(
            months_data=months_data, year=self.year
        )

    def plot_yearly_summary(self) -> Figure | None:
        """Build a yearly summary with a heatmap and mean-value trend line.

        Returns:
            Matplotlib Figure or None if no data is available.
        """
        if not self.data:
            logging.warning("No data for plotting")
            return None

        return self.plotter.plot_summary(data=self.data, year=self.year)

    def close(self) -> None:
        """Close database connection."""
        self.repository.close()
