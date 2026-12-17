
import importlib

import pytest

from models.japan_destinator import JapanDestinator
from models.prefecture import Prefecture
from models.user import User
from routes.length import haversine


japan_destinator_routes = importlib.import_module(
    "routes.japan_destinator"
)


def get_prefectures():
    """テスト用の都道府県を取得する。"""
    prefectures = list(
        Prefecture.select().order_by(Prefecture.id)
    )
    assert len(prefectures) >= 2
    return prefectures[0], prefectures[1]


def test_japan_destinator_list(client):
    """登録結果一覧が表示される。"""
    response = client.get("/japan_destinators/")

    assert response.status_code == 200
    assert "まだ登録がありません".encode() in response.data


def test_add_japan_destinator(client, monkeypatch):
    """ランダム座標を使って登録結果を追加できる。"""
    prefecture, _ = get_prefectures()

    monkeypatch.setattr(
        japan_destinator_routes,
        "get_random_japan_land_point",
        lambda: (35.0, 139.0),
    )

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_name": "テスト太郎",
            "prefecture_id": str(prefecture.id),
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith(
        "/japan_destinators/"
    )

    destination = JapanDestinator.get()

    assert destination.user.name == "テスト太郎"
    assert destination.prefecture.id == prefecture.id
    assert destination.random_lat == 35.0
    assert destination.random_lon == 139.0

    expected_distance = haversine(
        prefecture.lat,
        prefecture.lon,
        35.0,
        139.0,
    )
    assert destination.distance_km == pytest.approx(
        expected_distance
    )


def test_add_japan_destinator_invalid_name(client):
    """名前が空の場合は登録せず、400を返す。"""
    prefecture, _ = get_prefectures()

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_name": "   ",
            "prefecture_id": str(prefecture.id),
        },
    )

    assert response.status_code == 400
    assert "名前を入力してください".encode() in response.data
    assert User.select().count() == 0
    assert JapanDestinator.select().count() == 0


def test_add_japan_destinator_invalid_prefecture(client):
    """存在しない都道府県IDの場合は登録しない。"""
    response = client.post(
        "/japan_destinators/add",
        data={
            "user_name": "テスト太郎",
            "prefecture_id": "999999",
        },
    )

    assert response.status_code == 400
    assert User.select().count() == 0
    assert JapanDestinator.select().count() == 0


def test_add_japan_destinator_random_point_error(
    client,
    monkeypatch,
):
    """ランダム地点の生成に失敗した場合は500を返す。"""

    def raise_error():
        raise RuntimeError("地点を生成できません")

    monkeypatch.setattr(
        japan_destinator_routes,
        "get_random_japan_land_point",
        raise_error,
    )

    prefecture, _ = get_prefectures()

    response = client.post(
        "/japan_destinators/add",
        data={
            "user_name": "テスト太郎",
            "prefecture_id": str(prefecture.id),
        },
    )

    assert response.status_code == 500
    assert User.select().count() == 0
    assert JapanDestinator.select().count() == 0


def test_edit_japan_destinator(client):
    """編集時はユーザー・都道府県・距離を更新し、座標を維持する。"""
    prefecture1, prefecture2 = get_prefectures()

    old_user = User.create(name="変更前ユーザー")

    destination = JapanDestinator.create(
        user=old_user,
        prefecture=prefecture1,
        random_lat=35.0,
        random_lon=139.0,
        distance_km=100.0,
    )

    original_lat = destination.random_lat
    original_lon = destination.random_lon

    response = client.post(
        f"/japan_destinators/edit/{destination.id}",
        data={
            "user_name": "変更後ユーザー",
            "prefecture_id": str(prefecture2.id),
        },
    )

    assert response.status_code == 302

    updated = JapanDestinator.get_by_id(destination.id)

    # ユーザーが変更されている
    assert updated.user.name == "変更後ユーザー"

    # 変更前のユーザーは残っている
    assert User.get_or_none(
        User.name == "変更前ユーザー"
    ) is not None

    # 都道府県が変更されている
    assert updated.prefecture.id == prefecture2.id

    # 距離が新しい都道府県を基準に再計算されている
    expected_distance = haversine(
        prefecture2.lat,
        prefecture2.lon,
        original_lat,
        original_lon,
    )
    assert updated.distance_km == pytest.approx(
        expected_distance
    )

    # ランダム座標は変更されていない
    assert updated.random_lat == original_lat
    assert updated.random_lon == original_lon


def test_edit_japan_destinator_invalid_name(client):
    """編集時に名前が空なら更新せず、400を返す。"""
    prefecture, _ = get_prefectures()
    user = User.create(name="変更前ユーザー")

    destination = JapanDestinator.create(
        user=user,
        prefecture=prefecture,
        random_lat=35.0,
        random_lon=139.0,
        distance_km=100.0,
    )

    response = client.post(
        f"/japan_destinators/edit/{destination.id}",
        data={
            "user_name": "   ",
            "prefecture_id": str(prefecture.id),
        },
    )

    assert response.status_code == 400

    updated = JapanDestinator.get_by_id(destination.id)

    assert updated.user.name == "変更前ユーザー"
    assert updated.random_lat == 35.0
    assert updated.random_lon == 139.0


def test_edit_japan_destinator_not_found(client):
    """存在しないIDを指定した場合は一覧へリダイレクトする。"""
    response = client.get(
        "/japan_destinators/edit/999999"
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith(
        "/japan_destinators/"
    )
