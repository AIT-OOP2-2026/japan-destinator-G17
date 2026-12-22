from datetime import datetime

import app as app_module
from models import JapanDestinator, Prefecture, User
from routes.stats import build_distance_histogram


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


# 登録済みの距離データがあるとトップページにヒストグラムの描画データが含まれる
def test_index_renders_histogram_data(client, test_db, monkeypatch):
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
        rows = list(JapanDestinator.select(JapanDestinator.distance_km))

    monkeypatch.setattr(
        app_module,
        "get_distance_histogram",
        lambda step_km=200: build_distance_histogram(
            [row.distance_km for row in rows if row.distance_km is not None],
            step_km=step_km,
        ),
    )

    response = client.get("/")

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "distanceHistogramChart" in body
    assert "200–400km" in body or r"200\u2013400km" in body


# 距離データが0件でもトップページは正常表示され空メッセージが出る
def test_index_empty_distances_shows_message(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_distance_histogram",
        lambda step_km=200: ([], []),
    )

    response = client.get("/")

    assert response.status_code == 200
    assert "まだ距離データがありません。" in response.get_data(as_text=True)