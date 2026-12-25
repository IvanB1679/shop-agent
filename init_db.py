import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SQL_FILE = BASE_DIR / "data" / "shop.sql"
DB_FILE = BASE_DIR / "shop.db"

if not SQL_FILE.exists():
    raise FileNotFoundError(f"Не найден файл: {SQL_FILE}")

if DB_FILE.exists():
    raise FileExistsError(
        "База shop.db уже существует"
    )

connection = sqlite3.connect(DB_FILE)

try:
    sql_script = SQL_FILE.read_text(encoding="utf-8")
    connection.executescript(sql_script)

    print("База данных успешно создана!")

    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    for (table_name,) in tables:
        count = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        print(f"{table_name}: {count} записей")

finally:
    connection.close()