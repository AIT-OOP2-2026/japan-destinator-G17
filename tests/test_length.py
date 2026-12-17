import pytest

from routes.length import haversine


# 同一座標どうしの直線距離は 0 km になる
def test_haversine_same_point_is_zero():
    assert haversine(35.69, 139.69, 35.69, 139.69) == pytest.approx(0.0)


# 東京付近から大阪付近までの直線距離がおおよそ 400 km 前後になる
def test_haversine_tokyo_to_osaka_approx():
    dist = haversine(35.69, 139.69, 34.69, 135.52)
    assert 390.0 < dist < 410.0