import pytest
from shapely.geometry import box
from routes.random_land import (
    get_random_japan_land_coords,
    get_random_japan_land_point,
)


def test_get_random_japan_land_coords_within_polygon():
    # テスト用のダミー矩形ポリゴン（本州付近）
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


def test_get_random_japan_land_point_returns_tuple():
    dummy_polygon = box(139.0, 35.0, 140.0, 36.0)
    lat, lon = get_random_japan_land_point(polygon=dummy_polygon)
    assert isinstance(lat, float)
    assert isinstance(lon, float)


def test_exceeds_max_attempts_raises_runtime_error():
    # 探索範囲外にあるポリゴンを渡して試行上限到達を検証
    outside_polygon = box(10.0, 10.0, 11.0, 11.0)
    with pytest.raises(RuntimeError):
        get_random_japan_land_coords(
            n=1,
            main_islands_only=True,
            max_attempts=5,
            polygon=outside_polygon,
        )