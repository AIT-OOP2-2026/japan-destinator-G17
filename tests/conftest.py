from unittest.mock import patch

import pytest
from peewee import SqliteDatabase

from models import MODELS

# app.py は import 時に本番の my_database.db を作るので、初期化を止めてから読み込む
with patch("models.initialize_database"):
    from app import app


@pytest.fixture(autouse=True)
def test_db():
    db = SqliteDatabase(":memory:")

    with db.bind_ctx(MODELS):
        db.create_tables(MODELS)
        yield db


@pytest.fixture
def client():
    return app.test_client()
