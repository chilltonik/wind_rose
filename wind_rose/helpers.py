import logging
from calendar import monthrange
from datetime import date

from wind_rose.constants import MONTH_TO_NUM


def get_last_day_of_month(year: int, month_name: str) -> date:
    """Возвращает последний день месяца"""
    month_num = MONTH_TO_NUM[month_name]
    last_day = monthrange(year, month_num)[1]
    return date(year, month_num, last_day)


def setup_logging(level: int = logging.INFO) -> None:
    """Configure logging for the wind_rose package."""
    logger = logging.getLogger("wind_rose")
    if logger.handlers:
        return
    logger.setLevel(level)
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(handler)
