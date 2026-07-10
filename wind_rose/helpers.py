from calendar import monthrange
from datetime import date


def get_last_day_of_month(year: int, month_name: str) -> date:
    """Возвращает последний день месяца"""
    months = {
        "January": 1,
        "February": 2,
        "March": 3,
        "April": 4,
        "May": 5,
        "June": 6,
        "July": 7,
        "August": 8,
        "September": 9,
        "October": 10,
        "November": 11,
        "December": 12,
    }
    month_num = months[month_name]
    last_day = monthrange(year, month_num)[1]
    return date(year, month_num, last_day)
