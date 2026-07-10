from params import DB_PATH, YEARLY_GOALS_TABLE_NAME

from wind_rose.db import WindRoseDB


def main():
    db = WindRoseDB(DB_PATH)

    cursor = db.conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {YEARLY_GOALS_TABLE_NAME}]")
    count = cursor.fetchone()[0]

    db.clear_table()

    print(f"Удалено {count} записей")
    db.close()


if __name__ == "__main__":
    main()
