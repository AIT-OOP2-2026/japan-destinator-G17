from peewee import SqliteDatabase

from models import MODELS, JapanDestinator, Prefecture, User
from routes.japan_destinator import (
    _delete_destination,
    _update_destination,
)


def test_create_and_query_japan_destinator():
    """登録結果を作成して正しく取得できることを確認する。"""
    test_db = SqliteDatabase(":memory:")

    with test_db.bind_ctx(MODELS):
        test_db.create_tables(MODELS)
        try:
            user = User.create(name="テスト太郎", age=25)
            pref = Prefecture.create(
                name="東京都",
                capital="新宿区",
                lat=35.69,
                lon=139.69,
            )
            record = JapanDestinator.create(
                user=user,
                prefecture=pref,
                random_lat=35.0,
                random_lon=139.0,
                distance_km=98.5,
            )

            fetched = JapanDestinator.get_by_id(record.id)

            assert fetched.user.id == user.id
            assert fetched.user.name == "テスト太郎"
            assert fetched.prefecture.id == pref.id
            assert fetched.prefecture.name == "東京都"
            assert fetched.random_lat == 35.0
            assert fetched.random_lon == 139.0
            assert fetched.distance_km == 98.5
            assert fetched.created_at is not None
        finally:
            test_db.drop_tables(MODELS)


def test_update_japan_destinator():
    """登録結果のユーザーと都道府県を更新できることを確認する。"""
    test_db = SqliteDatabase(":memory:")

    with test_db.bind_ctx(MODELS):
        test_db.create_tables(MODELS)
        try:
            user1 = User.create(name="テスト太郎", age=25)
            user2 = User.create(name="テスト花子", age=24)

            pref1 = Prefecture.create(
                name="東京都",
                capital="新宿区",
                lat=35.69,
                lon=139.69,
            )
            pref2 = Prefecture.create(
                name="大阪府",
                capital="大阪市",
                lat=34.69,
                lon=135.50,
            )

            record = JapanDestinator.create(
                user=user1,
                prefecture=pref1,
                random_lat=35.0,
                random_lon=139.0,
                distance_km=98.5,
            )

            _update_destination(record, user2, pref2)

            fetched = JapanDestinator.get_by_id(record.id)

            assert fetched.user.id == user2.id
            assert fetched.prefecture.id == pref2.id
            assert fetched.random_lat == 35.0
            assert fetched.random_lon == 139.0
            assert fetched.distance_km >= 0
        finally:
            test_db.drop_tables(MODELS)


def test_delete_japan_destinator():
    """登録結果を削除できることを確認する。"""
    test_db = SqliteDatabase(":memory:")

    with test_db.bind_ctx(MODELS):
        test_db.create_tables(MODELS)
        try:
            user = User.create(name="テスト太郎", age=25)
            pref = Prefecture.create(
                name="東京都",
                capital="新宿区",
                lat=35.69,
                lon=139.69,
            )

            record = JapanDestinator.create(
                user=user,
                prefecture=pref,
                random_lat=35.0,
                random_lon=139.0,
                distance_km=98.5,
            )

            record_id = record.id

            _delete_destination(record)

            assert JapanDestinator.get_or_none(
                JapanDestinator.id == record_id
            ) is None
        finally:
            test_db.drop_tables(MODELS)