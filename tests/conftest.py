# 担当: B（ユーザーと全体）
# Author: k20073kk

from unittest.mock import patch

import pytest
from peewee import SqliteDatabase

from models import MODELS


# 本番DBの初期化を防ぐため、初期化処理を一時的に無効化してアプリを読み込む
with patch("models.initialize_database"):
    from app import app


# 各テストを独立したメモリDBで実行し、本番データへの影響を防ぐ
@pytest.fixture(autouse=True)
def test_db():
    database = SqliteDatabase(":memory:")

    with database.bind_ctx(MODELS):
        database.connect()
        database.create_tables(MODELS)

        yield database

        database.drop_tables(MODELS)
        database.close()


# Flaskの画面・ルート処理をテストするためのクライアントを用意する
@pytest.fixture
def client():
    return app.test_client()