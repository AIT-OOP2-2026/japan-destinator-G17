import pytest
from peewee import IntegrityError, SqliteDatabase

from models import MODELS, Prefecture


def test_create_and_query_prefecture():
    test_db = SqliteDatabase(":memory:")

    with test_db.bind_ctx(MODELS):
        test_db.create_tables(MODELS)
        try:
            pref = Prefecture.create(
                name="愛知県",
                capital="名古屋市",
                lat=35.18,
                lon=136.91,
            )
            fetched = Prefecture.get_by_id(pref.id)
            assert fetched.name == "愛知県"
            assert fetched.capital == "名古屋市"
            assert fetched.lat == pytest.approx(35.18)
            assert fetched.lon == pytest.approx(136.91)
        finally:
            test_db.drop_tables(MODELS)


def test_prefecture_name_unique_constraint():
    test_db = SqliteDatabase(":memory:")

    with test_db.bind_ctx(MODELS):
        test_db.create_tables(MODELS)
        try:
            Prefecture.create(
                name="東京都",
                capital="新宿区",
                lat=35.69,
                lon=139.69,
            )
            with pytest.raises(IntegrityError):
                Prefecture.create(
                    name="東京都",
                    capital="新宿区",
                    lat=35.69,
                    lon=139.69,
                )
        finally:
            test_db.drop_tables(MODELS)