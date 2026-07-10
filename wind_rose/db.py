import sqlite3
from datetime import date
from pathlib import Path
from typing import Optional

from params import DB_PATH, YEARLY_GOALS_TABLE_NAME


class WindRoseDB:
    def __init__(
        self,
        db_path: Path = Path(DB_PATH),
        schema_path: Path = Path("wind_rose/schemas/yearly_goals.sql"),
    ):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_db(file_path=schema_path)

    def _init_db(self, file_path: Path):
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
            queries = [q.strip() for q in content.split(";") if q.strip()]

            for query in queries:
                print(query)
                # Выполняем каждый запрос
                self.conn.execute(query)
                self.conn.commit()

    def save(
        self,
        month: str,
        category: str,
        value: int,
        year: int = None,
        record_date: date = None,
    ) -> int:
        """Сохраняет одну запись"""
        if year is None:
            year = date.today().year
        if record_date is None:
            record_date = date.today()

        cursor = self.conn.cursor()
        cursor.execute(
            f"""
            INSERT INTO {YEARLY_GOALS_TABLE_NAME} (record_date, year, month, category, value)
            VALUES (?, ?, ?, ?, ?)
        """,
            (record_date, year, month, category, value),
        )
        self.conn.commit()
        return cursor.lastrowid

    def save_month(
        self,
        data: dict[str, int],
        month: str,
        year: int = None,
        record_date: date = None,
    ) -> int:
        """Сохраняет все категории за месяц"""
        if year is None:
            year = date.today().year
        if record_date is None:
            record_date = date.today()

        cursor = self.conn.cursor()
        count = 0
        for category, value in data.items():
            cursor.execute(
                f"""
                INSERT INTO {YEARLY_GOALS_TABLE_NAME} (record_date, year, month, category, value)
                VALUES (?, ?, ?, ?, ?)
            """,
                (record_date, year, month, category, value),
            )
            count += 1
        self.conn.commit()
        return count

    def get_history(self, category: str) -> list[dict]:
        """Получает историю изменений по категории"""
        cursor = self.conn.cursor()
        cursor.execute(
            f"""
            SELECT record_date, month, year, value, created_at
            FROM {YEARLY_GOALS_TABLE_NAME}
            WHERE category = ?
            ORDER BY record_date DESC, created_at DESC
        """,
            (category,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_latest(self, category: str) -> Optional[dict]:
        """Получает последнее значение по категории"""
        cursor = self.conn.cursor()
        cursor.execute(
            f"""
            SELECT * FROM {YEARLY_GOALS_TABLE_NAME}
            WHERE category = ?
            ORDER BY record_date DESC, created_at DESC
            LIMIT 1
        """,
            (category,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_date(self, record_date: date) -> list[dict]:
        """Получает все записи за конкретную дату"""
        cursor = self.conn.cursor()
        cursor.execute(
            f"""
            SELECT month, category, value
            FROM {YEARLY_GOALS_TABLE_NAME}
            WHERE record_date = ?
        """,
            (record_date,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def clear_table(self):
        """Удаляет все записи"""
        self.conn.execute(f"DELETE FROM {YEARLY_GOALS_TABLE_NAME}")
        self.conn.commit()

    def close(self):
        self.conn.close()
