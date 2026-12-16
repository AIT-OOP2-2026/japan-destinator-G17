from peewee import SqliteDatabase

from models import MODELS, JapanDestinator, Prefecture, User


def test_create_and_query_japan_destinator():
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