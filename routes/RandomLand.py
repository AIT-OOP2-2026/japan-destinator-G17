import random
import geopandas as gpd
from shapely.geometry import Point

NATURAL_EARTH_URL = (
    "https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_0_countries.zip"
)
_JAPAN_POLYGON = None


def get_japan_polygon():
    """日本の国境ポリゴンを取得（初回のみ読み込みキャッシュ）"""
    global _JAPAN_POLYGON
    if _JAPAN_POLYGON is None:
        world = gpd.read_file(NATURAL_EARTH_URL)
        _JAPAN_POLYGON = world[world["NAME"] == "Japan"].geometry.union_all()
    return _JAPAN_POLYGON


def get_random_japan_land_coords(n=1, main_islands_only=False):
    """日本の陸地からランダムな (緯度, 経度) のリストを返す"""
    if n < 1:
        return []

    if main_islands_only:
        min_lat, max_lat = 30.0, 45.6
        min_lon, max_lon = 129.0, 145.9
    else:
        min_lat, max_lat = 20.4, 45.6
        min_lon, max_lon = 122.9, 154.0

    japan_polygon = get_japan_polygon()
    results = []

    while len(results) < n:
        lat = random.uniform(min_lat, max_lat)
        lon = random.uniform(min_lon, max_lon)

        # Shapelyは (経度, 緯度) の順で指定
        if japan_polygon.contains(Point(lon, lat)):
            results.append((lat, lon))

    return results


def get_random_japan_land_point(main_islands_only=False):
    """日本の陸地からランダムな (緯度, 経度) を1点返す"""
    return get_random_japan_land_coords(n=1, main_islands_only=main_islands_only)[0]