from datetime import datetime

import pytest

from models import JapanDestinator, Prefecture, User
from routes.stats import build_distance_histogram, get_distance_histogram


# 距離が空の場合は空のラベルと件数を返す
def test_build_distance_histogram_empty():
    labels, counts = build_distance_histogram([], step_km=200)

    assert labels == []
    assert counts == []


# 距離データから指定幅ごとの区間ラベルと件数を集計できる
def test_build_distance_histogram_bins():
    labels, counts = build_distance_histogram([50.0, 210.0, 390.0], step_km=200)

    assert labels == ["0–200km", "200–400km"]
    assert counts == [1, 2]


# 境界値（0.0 や 200.0）が正しい区間に入ることを確認する
def test_build_distance_histogram_boundaries():
    labels, counts = build_distance_histogram([0.0, 200.0], step_km=200)

    assert labels == ["0–200km", "200–400km"]
    assert counts == [1, 1]


# step_km が 0 以下の場合は ValueError を送出する
@pytest.mark.parametrize("invalid_step", [0, -200])
def test_build_distance_histogram_invalid_step(invalid_step):
    with pytest.raises(ValueError):
        build_distance_histogram([100.0], step_km=invalid_step)


# 負の距離が含まれる場合は ValueError を送出する
def test_build_distance_histogram_negative_distance():
    with pytest.raises(ValueError):
        build_distance_histogram([-1.0], step_km=200)


# DB から取得した距離データをもとにヒストグラムを集計できる
def test_get_distance_histogram_from_db(test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        user = User.create(name="テスト太郎")
        pref = Prefecture.get(Prefecture.name == "愛知県")
        JapanDestinator.create(
            user=user,
            prefecture=pref,
            random_lat=35.0,
            random_lon=137.0,
            distance_km=250.0,
            created_at=datetime(2026, 12, 22, 12, 0, 0),
        )

        labels, counts = get_distance_histogram(step_km=200)

    assert labels == ["0–200km", "200–400km"]
    assert counts == [0, 1]


# 登録済みの距離データがあるとトップページにヒストグラムの描画データが含まれる
def test_index_renders_histogram_data(client, test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        user = User.create(name="テスト太郎")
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
    assert "distanceHistogramChart" in body
    assert "200–400km" in body or r"200\u2013400km" in body


# 距離データが0件でもトップページは正常表示され空メッセージが出る
def test_index_empty_distances_shows_message(client, test_db):
    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        response = client.get("/")

    assert response.status_code == 200
    assert "まだ距離データがありません。" in response.get_data(as_text=True)


# 集計時に ValueError が発生した場合は空メッセージではなくエラー表示になる
def test_index_histogram_value_error_shows_error_message(
    client, test_db, monkeypatch
):
    def raise_value_error():
        raise ValueError("limit exceeded")

    monkeypatch.setattr("app.get_distance_histogram", raise_value_error)

    with test_db.bind_ctx([User, Prefecture, JapanDestinator]):
        response = client.get("/")

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "距離ヒストグラムを集計できませんでした。" in body
    assert "まだ距離データがありません。" not in body


# 負の距離・NaN・無限大が含まれる場合は ValueError を送出する
@pytest.mark.parametrize(
    "invalid_distance",
    [-1.0, float("nan"), float("inf"), float("-inf")],
)
def test_build_distance_histogram_invalid_distance(invalid_distance):
    with pytest.raises(ValueError):
        build_distance_histogram([invalid_distance], step_km=200)


# 区間数が上限（1000）を超える場合は ValueError を送出する
def test_build_distance_histogram_too_many_bins():
    with pytest.raises(ValueError):
        build_distance_histogram([200_000.0], step_km=200)