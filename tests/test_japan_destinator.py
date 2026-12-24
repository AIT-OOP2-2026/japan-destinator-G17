from datetime import datetime

from models import JapanDestinator, Prefecture, User
from routes.japan_destinator import (
    _delete_destination,
    _update_destination,
)


# JapanDestinator を作成すると user と prefecture の外部キーおよび backref で参照できる
def test_create_japan_destinator_and_relations(test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎", age=20)
        dest = JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=123.456,
        )

        assert dest.id is not None
        assert dest.user.id == user.id
        assert dest.prefecture.id == aichi.id
        assert dest.random_lat == 35.1815
        assert dest.random_lon == 136.9066
        assert dest.distance_km == 123.456
        assert isinstance(dest.created_at, datetime)
        assert dest in user.destinations
        assert dest in aichi.destinations


# 登録結果のユーザーと都道府県を更新できることを確認する
def test_update_japan_destinator(test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        osaka = Prefecture.get(Prefecture.name == "大阪府")

        user1 = User.create(name="テスト太郎", age=20)
        user2 = User.create(name="テスト花子", age=21)

        dest = JapanDestinator.create(
            user=user1,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=123.456,
        )

        original_lat = dest.random_lat
        original_lon = dest.random_lon

        _update_destination(dest, user2, osaka)

        updated = JapanDestinator.get_by_id(dest.id)

        assert updated.user.id == user2.id
        assert updated.prefecture.id == osaka.id
        assert updated.random_lat == original_lat
        assert updated.random_lon == original_lon
        assert updated.distance_km >= 0


# 登録結果を削除するとデータベースから取得できなくなることを確認する
def test_delete_japan_destinator(test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎", age=20)

        dest = JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=123.456,
        )

        dest_id = dest.id

        _delete_destination(dest)

        assert JapanDestinator.get_or_none(
            JapanDestinator.id == dest_id
        ) is None