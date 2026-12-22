from datetime import datetime

import pytest

from models import JapanDestinator, Prefecture, User
from routes.stats import (
    MAX_USER_MAX_ITEMS,
    build_user_max_distances,
    get_user_max_distances,
)


# レコードが空の場合は空のラベルと値を返す
def test_build_user_max_distances_empty():
    labels, values = build_user_max_distances([])

    assert labels == []
    assert values == []


# ユーザーごとの最長距離を降順・小数第1位丸めで集計できる（同姓同名も別扱い）
def test_build_user_max_distances_ranking_and_rounding():
    labels, values = build_user_max_distances([
        (1, "A", 120.34),
        (2, "B", 540.78),
        (1, "A", 310.26),
        (3, "A", 200.0),
        (4, "C", None),
    ])

    assert labels == ["B", "A", "A"]
    assert values == [540.8, 310.3, 200.0]


# 負数・NaN・無限大が含まれる場合は ValueError を送出する
@pytest.mark.parametrize(
    "invalid_distance",
    [-1.0, float("nan"), float("inf"), float("-inf")],
)
def test_build_user_max_distances_invalid_distance(invalid_distance):
    with pytest.raises(ValueError):
        build_user_max_distances([(1, "A", invalid_distance)])


# MAX_USER_MAX_ITEMS を超えるユーザー数の場合は ValueError を送出する
def test_build_user_max_distances_too_many_users():
    records = [(i, f"user_{i}", 10.0) for i in range(MAX_USER_MAX_ITEMS + 1)]
    with pytest.raises(ValueError):
        build_user_max_distances(records)


# DB からユーザーごとの最長距離を集計できる
def test_get_user_max_distances_from_db(test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        user_a = User.create(name="ユーザーA", age=20)
        user_b = User.create(name="ユーザーB", age=22)
        pref = Prefecture.get(Prefecture.name == "愛知県")

        JapanDestinator.create(
            user=user_a,
            prefecture=pref,
            random_lat=35.0,
            random_lon=137.0,
            distance_km=120.0,
            created_at=datetime(2026, 12, 22, 12, 0, 0),
        )
        JapanDestinator.create(
            user=user_a,
            prefecture=pref,
            random_lat=35.1,
            random_lon=137.1,
            distance_km=345.67,
            created_at=datetime(2026, 12, 22, 12, 5, 0),
        )
        JapanDestinator.create(
            user=user_b,
            prefecture=pref,
            random_lat=35.2,
            random_lon=137.2,
            distance_km=500.0,
            created_at=datetime(2026, 12, 22, 12, 10, 0),
        )

        labels, values = get_user_max_distances()

    assert labels == ["ユーザーB", "ユーザーA"]
    assert values == [500.0, 345.7]


# 登録済みデータがあるとトップページに横棒グラフの描画データが含まれる
def test_index_renders_user_max_distance_data(client, test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        user = User.create(name="テスト太郎", age=20)
        pref = Prefecture.get(Prefecture.name == "愛知県")
        JapanDestinator.create(
            user=user,
            prefecture=pref,
            random_lat=35.0,
            random_lon=137.0,
            distance_km=250.0,
            created_at=datetime(2026, 12, 22, 12, 0, 0),
        )

        response = client.get("/")

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "userMaxDistanceChart" in body
    assert "テスト太郎" in body or r"\u30c6\u30b9\u30c8\u592a\u90ce" in body


# ユーザー距離データが0件でも空メッセージが表示される
def test_index_empty_user_max_distance_shows_message(client, test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        response = client.get("/")

    assert response.status_code == 200
    assert "まだユーザーごとの距離データがありません。" in response.get_data(as_text=True)