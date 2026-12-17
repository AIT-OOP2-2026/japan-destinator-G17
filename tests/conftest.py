from unittest.mock import patch

import pytest
from peewee import SqliteDatabase

from models import MODELS, seed_prefectures

# app.py は import 時に本番の my_database.db を作るので、初期化を止めてから読み込む
with patch("models.initialize_database"):
    from app import app


@pytest.fixture(autouse=True)
def test_db():
    # テストごとに独立したインメモリ DB を作り、外部キー制約と初期都道府県データを整える
    db = SqliteDatabase(":memory:", pragmas={"foreign_keys": 1})

    with db.bind_ctx(MODELS):
        db.create_tables(MODELS)
        seed_prefectures()
        yield db


@pytest.fixture
def client():
    return app.test_client()