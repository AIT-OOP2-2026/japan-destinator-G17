from datetime import datetime

from models import JapanDestinator, Prefecture, User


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