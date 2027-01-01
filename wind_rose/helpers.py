from argparse import ArgumentTypeError
from calendar import monthrange
from datetime import date

from wind_rose.constants import MONTH_TO_NUM


def get_last_day_of_month(year: int, month_name: str) -> date:
    """Возвращает последний день месяца"""
    month_num = MONTH_TO_NUM[month_name]
    last_day = monthrange(year, month_num)[1]
    return date(year, month_num, last_day)


def parse_year(value: str) -> int:
    if not value.isdecimal() or len(value) != 4 or int(value) == 0:
        raise ArgumentTypeError("enter a four-digit year, such as 2027")
    return int(value)
