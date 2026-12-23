from datetime import datetime

import pytest

from models import JapanDestinator, Prefecture, User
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


# 登録結果が0件の場合は一覧画面に未登録メッセージを表示する
def test_japan_destinator_list_empty(client) -> None:
    response = client.get("/japan_destinators/")

    assert response.status_code == 200
    assert "まだ登録がありません" in response.text


# 登録結果一覧に登録済みのユーザー名・都道府県名・距離が表示される
def test_japan_destinator_list_shows_records(client) -> None:
    aichi = Prefecture.get(Prefecture.name == "愛知県")
    user = User.create(name="テスト太郎")
    JapanDestinator.create(
        user=user,
        prefecture=aichi,
        random_lat=35.1815,
        random_lon=136.9066,
        distance_km=123.456,
    )

    response = client.get("/japan_destinators/")

    assert response.status_code == 200
    assert "テスト太郎" in response.text
    assert "愛知県" in response.text
    assert "123.5" in response.text


# 登録結果追加画面を正常に表示できる
def test_japan_destinator_add_page(client) -> None:
    response = client.get("/japan_destinators/add")

    assert response.status_code == 200
    assert "愛知県" in response.text


# 固定座標に差し替えた状態で登録結果を新規追加できる
def test_add_japan_destinator(client, monkeypatch: pytest.MonkeyPatch) -> None:
    fixed_lat, fixed_lon = 35.6812, 139.7671
    monkeypatch.setattr(
        "routes.japan_destinator.get_random_japan_land_point",
        lambda: (fixed_lat, fixed_lon),
    )
    aichi = Prefecture.get(Prefecture.name == "愛知県")

    response = client.post(
        "/japan_destinators/add",
        data={"user_name": "田中", "prefecture_id": str(aichi.id)},
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/japan_destinators/"

    saved = JapanDestinator.get()
    expected_distance = haversine(aichi.lat, aichi.lon, fixed_lat, fixed_lon)
    assert saved.user.name == "田中"
    assert saved.prefecture.id == aichi.id
    assert saved.random_lat == fixed_lat
    assert saved.random_lon == fixed_lon
    assert saved.distance_km == pytest.approx(expected_distance)


# ユーザー名が空白のみの場合は新規登録を拒否する
def test_add_japan_destinator_empty_name(client) -> None:
    aichi = Prefecture.get(Prefecture.name == "愛知県")

    response = client.post(
        "/japan_destinators/add",
        data={"user_name": "   ", "prefecture_id": str(aichi.id)},
    )

    assert response.status_code == 400
    assert "名前を入力してください。" in response.text
    assert User.select().count() == 0
    assert JapanDestinator.select().count() == 0


# 存在しない都道府県IDを指定した場合は新規登録を拒否する
def test_add_japan_destinator_invalid_prefecture(client) -> None:
    response = client.post(
        "/japan_destinators/add",
        data={"user_name": "田中", "prefecture_id": "9999"},
    )

    assert response.status_code == 400
    assert "存在しない都道府県が指定されました。" in response.text
    assert User.select().count() == 0
    assert JapanDestinator.select().count() == 0


# ランダム地点の生成に失敗した場合は500を返し、データを保存しない
def test_add_japan_destinator_random_point_failure(
    client,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _raise_error() -> tuple[float, float]:
        raise RuntimeError("生成失敗")

    monkeypatch.setattr(
        "routes.japan_destinator.get_random_japan_land_point",
        _raise_error,
    )
    aichi = Prefecture.get(Prefecture.name == "愛知県")

    response = client.post(
        "/japan_destinators/add",
        data={"user_name": "田中", "prefecture_id": str(aichi.id)},
    )

    assert response.status_code == 500
    assert "ランダム地点の生成に失敗しました" in response.text
    assert User.select().count() == 0
    assert JapanDestinator.select().count() == 0


# 登録結果編集画面に現在のユーザー名が表示される
def test_japan_destinator_edit_page(client) -> None:
    aichi = Prefecture.get(Prefecture.name == "愛知県")
    user = User.create(name="田中")
    dest = JapanDestinator.create(
        user=user,
        prefecture=aichi,
        random_lat=35.6812,
        random_lon=139.7671,
        distance_km=250.0,
    )

    response = client.get(f"/japan_destinators/edit/{dest.id}")

    assert response.status_code == 200
    assert "田中" in response.text


# 存在しない登録結果IDの編集は一覧へリダイレクトする
def test_japan_destinator_edit_missing_redirects(client) -> None:
    response = client.get("/japan_destinators/edit/999")

    assert response.status_code == 302
    assert response.headers["Location"] == "/japan_destinators/"


# 編集時にランダム座標を保ったままユーザー・都道府県・距離を更新できる
def test_edit_japan_destinator_recalculates_distance(client) -> None:
    aichi = Prefecture.get(Prefecture.name == "愛知県")
    tokyo = Prefecture.get(Prefecture.name == "東京都")
    user = User.create(name="田中")
    orig_lat, orig_lon = 35.0116, 135.7681
    dest = JapanDestinator.create(
        user=user,
        prefecture=aichi,
        random_lat=orig_lat,
        random_lon=orig_lon,
        distance_km=haversine(aichi.lat, aichi.lon, orig_lat, orig_lon),
    )

    response = client.post(
        f"/japan_destinators/edit/{dest.id}",
        data={"user_name": "佐藤", "prefecture_id": str(tokyo.id)},
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/japan_destinators/"

    updated = JapanDestinator.get_by_id(dest.id)
    assert updated.user.name == "佐藤"
    assert updated.prefecture.id == tokyo.id
    assert updated.random_lat == orig_lat
    assert updated.random_lon == orig_lon
    assert updated.distance_km == pytest.approx(
        haversine(tokyo.lat, tokyo.lon, orig_lat, orig_lon)
    )


# 編集時にユーザー名が空欄の場合は400を返し、データを変更しない
def test_edit_japan_destinator_empty_name(client) -> None:
    aichi = Prefecture.get(Prefecture.name == "愛知県")
    user = User.create(name="田中")
    dest = JapanDestinator.create(
        user=user,
        prefecture=aichi,
        random_lat=35.0116,
        random_lon=135.7681,
        distance_km=105.0,
    )

    response = client.post(
        f"/japan_destinators/edit/{dest.id}",
        data={"user_name": "", "prefecture_id": str(aichi.id)},
    )

    assert response.status_code == 400
    assert "名前を入力してください。" in response.text
    unchanged = JapanDestinator.get_by_id(dest.id)
    assert unchanged.user.name == "田中"
    assert unchanged.prefecture.id == aichi.id