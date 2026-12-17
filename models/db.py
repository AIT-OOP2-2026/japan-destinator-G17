from pathlib import Path

from peewee import SqliteDatabase

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "my_database.db"

# SQLite は既定で外部キー制約を検査しないため、リレーション整合性を保つよう有効化する
db = SqliteDatabase(
    str(DB_PATH),
    pragmas={"foreign_keys": 1},
)