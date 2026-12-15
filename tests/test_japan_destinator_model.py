from peewee import SqliteDatabase
from models.japan_destinator import JapanDestinator


def test_create_and_query_japan_destinator():
    test_db = SqliteDatabase(":memory:")
    test_db.bind([JapanDestinator], bind_refs=False, bind_backrefs=False)
    test_db.connect()
    test_db.create_tables([JapanDestinator])

    try:
        record = JapanDestinator.create(
            user_name="テスト太郎",
            prefecture="東京都",
            random_lat=35.0,
            random_lon=139.0,
            distance_km=98.5,
        )
        fetched = JapanDestinator.get_by_id(record.id)
        assert fetched.user_name == "テスト太郎"
        assert fetched.prefecture == "東京都"
        assert fetched.random_lat == 35.0
        assert fetched.random_lon == 139.0
        assert fetched.distance_km == 98.5
        assert fetched.created_at is not None
    finally:
        test_db.drop_tables([JapanDestinator])
        test_db.close()