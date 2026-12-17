from peewee import SqliteDatabase

from models import MODELS
from models.user import User
from models.japan_destinator import JapanDestinator


def test_create_and_query_japan_destinator():
    test_db = SqliteDatabase(":memory:")

    with test_db.bind_ctx(MODELS):
        test_db.create_tables(MODELS)

        try:
            user = User.create(name="テスト太郎")

            record = JapanDestinator.create(
                user=user,
                a_lat=35.6812,
                a_lon=139.7671,
                b_lat=34.7024,
                b_lon=135.4959,
                distance_km=400.0,
            )

            fetched = JapanDestinator.get_by_id(record.id)

            assert fetched.user.id == user.id
            assert fetched.user.name == "テスト太郎"
            assert fetched.a_lat == 35.6812
            assert fetched.a_lon == 139.7671
            assert fetched.b_lat == 34.7024
            assert fetched.b_lon == 135.4959
            assert fetched.distance_km == 400.0
            assert fetched.created_at is not None

        finally:
            test_db.drop_tables(MODELS)
