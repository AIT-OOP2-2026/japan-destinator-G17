from datetime import datetime

import pytest

from models import JapanDestinator, Prefecture, User
from routes.stats import (
    MAX_PREF_AVG_ITEMS,
    build_prefecture_avg_distances,
    build_prefecture_stats,
    get_prefecture_avg_distances,
    get_prefecture_stats,
)


# レコードが空の場合は空のラベルと値を返す
def test_build_prefecture_avg_distances_empty():
    labels, values = build_prefecture_avg_distances([])

    assert labels == []
    assert values == []


# 都道府県ごとの平均距離を降順・小数第1位丸めで集計でき、同名の別IDを区別する
def test_build_prefecture_avg_distances_ranking_and_rounding():
    labels, values = build_prefecture_avg_distances([
        (1, "A県", 100.0),
        (1, "A県", 200.0),
        (2, "B県", 540.78),
        (3, "A県", 400.0),
        (4, "C県", None),
    ])

    assert labels == ["B県", "A県", "A県"]
    assert values == [540.8, 400.0, 150.0]


# 負数・NaN・無限大が含まれる場合は ValueError を送出する
@pytest.mark.parametrize(
    "invalid_distance",
    [-1.0, float("nan"), float("inf"), float("-inf")],
)
def test_build_prefecture_avg_distances_invalid_distance(invalid_distance):
    with pytest.raises(ValueError):
        build_prefecture_avg_distances([(1, "愛知県", invalid_distance)])


# MAX_PREF_AVG_ITEMS を超える件数の場合は ValueError を送出する
def test_build_prefecture_avg_distances_too_many_items():
    records = [(i, f"pref_{i}", 10.0) for i in range(MAX_PREF_AVG_ITEMS + 1)]
    with pytest.raises(ValueError):
        build_prefecture_avg_distances(records)


# 都道府県ごとの平均距離と登録件数を同時に集計できる
def test_build_prefecture_stats_with_counts():
    labels, values, counts = build_prefecture_stats([
        (1, "愛知県", 150.0, 2),
        (2, "東京都", 540.78, 1),
    ])

    assert labels == ["東京都", "愛知県"]
    assert values == [540.8, 150.0]
    assert counts == [1, 2]


# record_count が 0 以下の場合は ValueError を送出する
@pytest.mark.parametrize("invalid_count", [0, -1])
def test_build_prefecture_stats_invalid_count(invalid_count):
    with pytest.raises(ValueError):
        build_prefecture_stats([(1, "愛知県", 150.0, invalid_count)])


# DB から都道府県ごとの平均距離と登録件数を集計できる
def test_get_prefecture_avg_distances_from_db(test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        user = User.create(name="テスト太郎", age=20)
        aichi = Prefecture.get(Prefecture.name == "愛知県")
        tokyo = Prefecture.get(Prefecture.name == "東京都")

        JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.0,
            random_lon=137.0,
            distance_km=100.0,
            created_at=datetime(2026, 12, 22, 12, 0, 0),
        )
        JapanDestinator.create(
            user=user,
            prefecture=aichi,
            random_lat=35.1,
            random_lon=137.1,
            distance_km=200.0,
            created_at=datetime(2026, 12, 22, 12, 5, 0),
        )
        JapanDestinator.create(
            user=user,
            prefecture=tokyo,
            random_lat=35.7,
            random_lon=139.7,
            distance_km=540.78,
            created_at=datetime(2026, 12, 22, 12, 10, 0),
        )

        labels, values = get_prefecture_avg_distances()
        stats_labels, stats_values, stats_counts = get_prefecture_stats()

    assert labels == ["東京都", "愛知県"]
    assert values == [540.8, 150.0]
    assert stats_labels == ["東京都", "愛知県"]
    assert stats_values == [540.8, 150.0]
    assert stats_counts == [1, 2]


# 登録済みデータがあるとトップページに都道府県平均グラフと登録件数が含まれる
def test_index_renders_prefecture_avg_distance_data(client, test_db):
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
    assert "prefAvgDistanceChart" in body
    assert "1件" in body
    assert "愛知県" in body or r"\u611b\u77e5\u770c" in body


# 都道府県距離データが0件でも空メッセージが表示される
def test_index_empty_prefecture_avg_distance_shows_message(client, test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        response = client.get("/")

    assert response.status_code == 200
    assert "まだ都道府県ごとの距離データがありません。" in response.get_data(as_text=True)