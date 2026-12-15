import math
import pytest
from routes.length import (
    calc_distance_from_prefecture,
    get_prefecture_coords,
    haversine,
    load_prefectures,
)


def test_haversine_same_point_is_zero():
    assert haversine(35.69, 139.69, 35.69, 139.69) == pytest.approx(0.0)


def test_haversine_tokyo_to_osaka_approx():
    # 東京都庁付近(35.69, 139.69) と 大阪府庁付近(34.69, 135.52) の直線距離は約400km前後
    dist = haversine(35.69, 139.69, 34.69, 135.52)
    assert 390.0 < dist < 410.0


def test_load_and_get_prefecture_coords():
    prefs = load_prefectures()
    assert "_comment" not in prefs
    assert len(prefs) == 47

    lat, lon = get_prefecture_coords("愛知県", prefs)
    assert lat == pytest.approx(35.18)
    assert lon == pytest.approx(136.91)


def test_calc_distance_from_prefecture():
    sample_data = {
        "東京都": {"capital": "新宿区", "lat": 35.69, "lon": 139.69}
    }
    dist = calc_distance_from_prefecture("東京都", 35.69, 139.69, sample_data)
    assert math.isclose(dist, 0.0, abs_tol=1e-9)


def test_invalid_prefecture_raises_value_error():
    with pytest.raises(ValueError):
        get_prefecture_coords("架空県", {})