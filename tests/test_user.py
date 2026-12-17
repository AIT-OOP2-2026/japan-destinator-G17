# 担当: B（ユーザーと全体）
# Author: k20073kk

import pytest
from peewee import IntegrityError, SqliteDatabase

from models.user import User


@pytest.fixture
def test_db():
    # 本番DBを変更しないため、テスト専用のメモリDBを使用する
    database = SqliteDatabase(":memory:")

    with database.bind_ctx([User]):
        database.connect()
        database.create_tables([User])

        yield database

        database.drop_tables([User])
        database.close()


# ユーザー名を正常に登録できる
def test_create_user(test_db):
    User.create(name="田中")

    assert User.select().count() == 1


# 登録したユーザー名を取得できる
def test_get_user_name(test_db):
    User.create(name="田中")

    user = User.get(User.name == "田中")

    assert user.name == "田中"


# 同じユーザー名を重複して登録できない
def test_duplicate_user_name(test_db):
    User.create(name="田中")

    with pytest.raises(IntegrityError):
        User.create(name="田中")


# ユーザー登録時にIDが自動生成される
def test_user_id_auto_increment(test_db):
    user = User.create(name="田中")

    assert user.id is not None