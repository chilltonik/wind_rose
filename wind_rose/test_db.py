from datetime import date

from wind_rose.db import WindRoseDB

# Создаем БД
db = WindRoseDB()

# Получаем историю по категории
history = db.get_history("Finances")
for row in history:
    print(f"{row['record_date']}: {row['value']}")

# Получаем последнее значение
latest = db.get_latest("Finances")
print(f"Последнее: {latest['value']}")

# Получаем данные за конкретную дату
records = db.get_by_date(date(2026, 2, 15))
for row in records:
    print(f"{row['month']} - {row['category']}: {row['value']}")

# Закрываем соединение
db.close()
