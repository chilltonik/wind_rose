from datetime import date

from db import WindRoseDB
from helpers import get_last_day_of_month

# Данные
data = {
    "January": {
        "Finances": 1,
        "Partnership": 5,
        "Physical form": 6,
        "Society": 10,
        "Trips": 0,
        "Culture": 5,
        "Technology": 4,
        "Languages": 0,
        "Health": 10,
    },
    "February": {
        "Finances": 10,
        "Partnership": 10,
        "Physical form": 10,
        "Society": 10,
        "Trips": 5,
        "Culture": 5,
        "Technology": 5,
        "Languages": 1,
        "Health": 6,
    },
    "March": {
        "Finances": 10,
        "Partnership": 8,
        "Physical form": 4,
        "Society": 6,
        "Trips": 10,
        "Culture": 5,
        "Technology": 2,
        "Languages": 0,
        "Health": 8,
    },
    "April": {
        "Finances": 8,
        "Partnership": 10,
        "Physical form": 6,
        "Society": 8,
        "Trips": 9,
        "Culture": 5,
        "Technology": 6,
        "Languages": 0,
        "Health": 10,
    },
    "May": {
        "Finances": 10,
        "Partnership": 7,
        "Physical form": 0,
        "Society": 5,
        "Trips": 10,
        "Culture": 6,
        "Technology": 2,
        "Languages": 0,
        "Health": 6,
    },
    "June": {
        "Finances": 10,
        "Partnership": 7,
        "Physical form": 6,
        "Society": 6,
        "Trips": 10,
        "Culture": 6,
        "Technology": 0,
        "Languages": 0,
        "Health": 5,
    },
    "July": {
        "Finances": 2,
        "Partnership": 3,
        "Physical form": 2,
        "Society": 3,
        "Trips": 2,
        "Culture": 4,
        "Technology": 0,
        "Languages": 0,
        "Health": 1,
    },
}

# Создаем БД и сохраняем
db = WindRoseDB()

year = 2026
today = date.today()

for month, categories in data.items():
    if month == "July":
        record_date = today
    else:
        # Остальные месяцы - последним днем месяца
        record_date = get_last_day_of_month(year, month)

    count = db.save_month(
        categories, month, year=year, record_date=record_date
    )
    print(f"✅ {month}: {count} записей, record_date = {record_date}")

db.close()
print("Все данные сохранены!")
