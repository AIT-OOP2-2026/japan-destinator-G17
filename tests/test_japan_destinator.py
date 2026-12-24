
from datetime import datetime

import pytest

from models import JapanDestinator, Prefecture, User
from routes.japan_destinator import (
    _delete_destination,
    _update_destination,
)
from routes.length import haversine


# JapanDestinator を作成すると user と prefecture の外部キーおよび backref で参照できる
def test_create_japan_destinator_and_relations(test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎")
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

        user1 = User.create(name="テスト太郎")
        user2 = User.create(name="テスト花子")

        destination = JapanDestinator.create(
            user=user1,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=0,
        )

        original_lat = destination.random_lat
        original_lon = destination.random_lon

        _update_destination(destination, user2, osaka)

        updated = JapanDestinator.get_by_id(destination.id)

        assert updated.user.id == user2.id
        assert updated.prefecture.id == osaka.id
        assert updated.random_lat == original_lat
        assert updated.random_lon == original_lon
        assert updated.distance_km == pytest.approx(
            haversine(
                osaka.lat,
                osaka.lon,
                original_lat,
                original_lon,
            )
        )


# 登録結果を削除できることを確認する
def test_delete_japan_destinator(test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎")

        destination = JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=0,
        )

        destination_id = destination.id

        _delete_destination(destination)

        assert JapanDestinator.get_or_none(
            JapanDestinator.id == destination_id
        ) is None


# 登録結果がない場合に一覧画面が表示されることを確認する
def test_japan_destinator_list_empty(client, test_db) -> None:
    response = client.get("/japan_destinators/")

    assert response.status_code == 200
    assert "まだ登録がありません".encode() in response.data


# 登録結果のユーザー名と都道府県が一覧に表示されることを確認する
def test_japan_destinator_list_shows_records(client, test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎")

        JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=123.5,
        )

    response = client.get("/japan_destinators/")

    assert response.status_code == 200
    assert "テスト太郎".encode() in response.data
    assert "愛知県".encode() in response.data
    assert "123.5".encode() in response.data


# 新規登録画面にユーザーと都道府県が表示されることを確認する
def test_add_japan_destinator_page(client, test_db) -> None:
    with test_db.bind_ctx([User, Prefecture]):
        user = User.create(name="テスト太郎")
        user_id = user.id

    response = client.get("/japan_destinators/add")

    assert response.status_code == 200
    assert "テスト太郎".encode() in response.data
    assert "愛知県".encode() in response.data
    assert str(user_id).encode() in response.data


# ランダム地点を生成して登録できることを確認する
def test_add_japan_destinator_success(
    client,
    test_db,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with test_db.bind_ctx([User, Prefecture]):
        user = User.create(name="テスト太郎")
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user_id = user.id
        prefecture_id = aichi.id

    monkeypatch.setattr(
        "routes.japan_destinator.get_random_japan_land_point",
        lambda: (35.1815, 136.9066),
    )

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_id": str(user_id),
            "prefecture_id": str(prefecture_id),
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert JapanDestinator.select().count() == 1

    destination = JapanDestinator.get()

    assert destination.user.id == user_id
    assert destination.prefecture.id == prefecture_id
    assert destination.random_lat == 35.1815
    assert destination.random_lon == 136.9066
    assert destination.distance_km == pytest.approx(
        haversine(
            destination.prefecture.lat,
            destination.prefecture.lon,
            35.1815,
            136.9066,
        )
    )


# ユーザーが未選択の場合に登録できないことを確認する
def test_add_japan_destinator_empty_user(client, test_db) -> None:
    with test_db.bind_ctx([Prefecture]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        prefecture_id = aichi.id

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_id": "",
            "prefecture_id": str(prefecture_id),
        },
    )

    assert response.status_code == 400
    assert JapanDestinator.select().count() == 0


# 存在しないユーザーを指定した場合に登録できないことを確認する
def test_add_japan_destinator_invalid_user(client, test_db) -> None:
    with test_db.bind_ctx([Prefecture]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        prefecture_id = aichi.id

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_id": "999999",
            "prefecture_id": str(prefecture_id),
        },
    )

    assert response.status_code == 400
    assert JapanDestinator.select().count() == 0


# 存在しない都道府県を指定した場合に登録できないことを確認する
def test_add_japan_destinator_invalid_prefecture(
    client,
    test_db,
) -> None:
    with test_db.bind_ctx([User]):
        user = User.create(name="テスト太郎")
        user_id = user.id

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_id": str(user_id),
            "prefecture_id": "999999",
        },
    )

    assert response.status_code == 400
    assert JapanDestinator.select().count() == 0


# ランダム地点の生成に失敗した場合に登録されないことを確認する
def test_add_japan_destinator_random_point_failure(
    client,
    test_db,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with test_db.bind_ctx([User, Prefecture]):
        user = User.create(name="テスト太郎")
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user_id = user.id
        prefecture_id = aichi.id

    def raise_error() -> tuple[float, float]:
        raise RuntimeError("ランダム地点の生成に失敗しました")

    monkeypatch.setattr(
        "routes.japan_destinator.get_random_japan_land_point",
        raise_error,
    )

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_id": str(user_id),
            "prefecture_id": str(prefecture_id),
        },
    )

    assert response.status_code == 500
    assert JapanDestinator.select().count() == 0


# 編集画面に登録済みの情報が表示されることを確認する
def test_edit_japan_destinator_page(client, test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎")

        destination = JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=0,
        )

        destination_id = destination.id

    response = client.get(
        f"/japan_destinators/edit/{destination_id}"
    )

    assert response.status_code == 200
    assert "テスト太郎".encode() in response.data
    assert "愛知県".encode() in response.data


# 存在しない登録結果の編集画面にアクセスすると一覧に戻ることを確認する
def test_edit_japan_destinator_not_found(client) -> None:
    response = client.get(
        "/japan_destinators/edit/999999",
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith(
        "/japan_destinators/"
    )


# 編集画面からユーザーと都道府県を更新できることを確認する
def test_edit_japan_destinator_update(client, test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        osaka = Prefecture.get(Prefecture.name == "大阪府")

        user1 = User.create(name="テスト太郎")
        user2 = User.create(name="テスト花子")

        destination = JapanDestinator.create(
            user=user1,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=0,
        )

        destination_id = destination.id
        original_lat = destination.random_lat
        original_lon = destination.random_lon
        user2_id = user2.id
        osaka_id = osaka.id

    response = client.post(
        f"/japan_destinators/edit/{destination_id}",
        data={
            "action": "update",
            "user_id": str(user2_id),
            "prefecture_id": str(osaka_id),
        },
        follow_redirects=True,
    )

    assert response.status_code == 200

    updated = JapanDestinator.get_by_id(destination_id)

    assert updated.user.id == user2_id
    assert updated.prefecture.id == osaka_id
    assert updated.random_lat == original_lat
    assert updated.random_lon == original_lon
    assert updated.distance_km == pytest.approx(
        haversine(
            updated.prefecture.lat,
            updated.prefecture.lon,
            original_lat,
            original_lon,
        )
    )


# 編集時にユーザーが未選択の場合は更新されないことを確認する
def test_edit_japan_destinator_empty_user(
    client,
    test_db,
) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎")

        destination = JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=0,
        )

        destination_id = destination.id
        user_id = user.id
        prefecture_id = aichi.id

    response = client.post(
        f"/japan_destinators/edit/{destination_id}",
        data={
            "action": "update",
            "user_id": "",
            "prefecture_id": str(prefecture_id),
        },
    )

    assert response.status_code == 400

    updated = JapanDestinator.get_by_id(destination_id)

    assert updated.user.id == user_id
    assert updated.prefecture.id == prefecture_id


# 存在しないユーザーを指定した場合は更新されないことを確認する
def test_edit_japan_destinator_invalid_user(
    client,
    test_db,
) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎")

        destination = JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=0,
        )

        destination_id = destination.id
        user_id = user.id
        prefecture_id = aichi.id

    response = client.post(
        f"/japan_destinators/edit/{destination_id}",
        data={
            "action": "update",
            "user_id": "999999",
            "prefecture_id": str(prefecture_id),
        },
    )

    assert response.status_code == 400

    updated = JapanDestinator.get_by_id(destination_id)

    assert updated.user.id == user_id
    assert updated.prefecture.id == prefecture_id


# 編集画面から登録結果を削除できることを確認する
def test_edit_japan_destinator_delete(client, test_db) -> None:
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        user = User.create(name="テスト太郎")

        destination = JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1815,
            random_lon=136.9066,
            distance_km=0,
        )

        destination_id = destination.id

    response = client.post(
        f"/japan_destinators/edit/{destination_id}",
        data={
            "action": "delete",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert JapanDestinator.get_or_none(
        JapanDestinator.id == destination_id
    ) is None
