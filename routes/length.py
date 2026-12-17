import math

EARTH_RADIUS_KM = 6371.0


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    d_lat_rad = math.radians(lat2 - lat1)
    d_lon_rad = math.radians(lon2 - lon1)

    # 浮動小数点誤差で三角関数の引数が [-1.0, 1.0] をわずかに超えるのを防ぐ
    sin_half_lat = max(-1.0, min(1.0, math.sin(d_lat_rad / 2.0)))
    sin_half_lon = max(-1.0, min(1.0, math.sin(d_lon_rad / 2.0)))

    haversine_a = (
        sin_half_lat**2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * (sin_half_lon**2)
    )
    # 浮動小数点誤差による sqrt 引数の負値や 1.0 超過を防ぐ
    clamped_a = max(0.0, min(1.0, haversine_a))
    central_angle = 2.0 * math.atan2(
        math.sqrt(clamped_a),
        math.sqrt(max(0.0, 1.0 - clamped_a)),
    )
    return EARTH_RADIUS_KM * central_angle