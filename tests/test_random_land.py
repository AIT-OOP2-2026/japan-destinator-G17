import json
from pathlib import Path

import pytest
from shapely.geometry import box, mapping

from routes.random_land import (
    get_random_japan_land_coords,
    get_random_japan_land_point,
    load_japan_polygon,
)


def _write_geojson(path: Path, features: list[dict]) -> Path:
    payload = {
        "type": "FeatureCollection",
        "features": features,
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


# ダミーの GeoJSON ファイルから陸地ポリゴンを読み込める
def test_load_japan_polygon_from_local_geojson(tmp_path: Path):
    geojson_path = _write_geojson(
        tmp_path / "dummy_land.geojson",
        [
            {
                "type": "Feature",
                "properties": {},
                "geometry": mapping(box(135.0, 34.5, 136.5, 35.5)),
            }
        ],
    )

    polygon = load_japan_polygon(geojson_path)
    assert not polygon.is_empty


# 存在しない地図ファイルを指定した場合は FileNotFoundError になる
def test_load_japan_polygon_missing_file_raises_file_not_found(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_japan_polygon(tmp_path / "missing.geojson")


# features が空の GeoJSON では読み込みに失敗して RuntimeError になる
def test_load_japan_polygon_empty_features_raises_runtime_error(tmp_path: Path):
    geojson_path = _write_geojson(tmp_path / "empty.geojson", [])

    with pytest.raises(RuntimeError):
        load_japan_polygon(geojson_path)


# 指定したポリゴン内のランダム座標を要求件数ぶん取得できる
def test_get_random_japan_land_coords_within_polygon():
    dummy_polygon = box(135.0, 34.5, 136.5, 35.5)

    coords = get_random_japan_land_coords(
        n=3,
        main_islands_only=True,
        polygon=dummy_polygon,
    )

    assert len(coords) == 3
    for lat, lon in coords:
        assert 34.5 <= lat <= 35.5
        assert 135.0 <= lon <= 136.5


# n が負数の場合は ValueError になる
def test_get_random_japan_land_coords_negative_n_raises_value_error():
    dummy_polygon = box(135.0, 34.5, 136.5, 35.5)

    with pytest.raises(ValueError):
        get_random_japan_land_coords(n=-1, polygon=dummy_polygon)


# 指定ポリゴンから (緯度, 経度) のタプルを 1 点取得できる
def test_get_random_japan_land_point_returns_tuple():
    dummy_polygon = box(139.0, 35.0, 140.0, 36.0)

    lat, lon = get_random_japan_land_point(polygon=dummy_polygon)

    assert isinstance(lat, float)
    assert isinstance(lon, float)
    assert 35.0 <= lat <= 36.0
    assert 139.0 <= lon <= 140.0


# 探索範囲外ポリゴンで試行上限に達した場合は RuntimeError になる
def test_exceeds_max_attempts_raises_runtime_error():
    outside_polygon = box(10.0, 10.0, 11.0, 11.0)

    with pytest.raises(RuntimeError):
        get_random_japan_land_coords(
            n=1,
            main_islands_only=True,
            max_attempts=5,
            polygon=outside_polygon,
        )