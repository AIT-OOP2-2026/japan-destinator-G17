import json
import random
import urllib.error
import urllib.request
from pathlib import Path
from shapely.geometry import Point, shape
from shapely.ops import unary_union

BASE_DIR = Path(__file__).resolve().parent.parent
LOCAL_JAPAN_GEOJSON = BASE_DIR / "data" / "japan_land.geojson"
# 固定バージョン/コミット指定のGeoJSON URL（timeout付きで取得）
FALLBACK_GEOJSON_URL = (
    "https://raw.githubusercontent.com/dataofjapan/land/master/japan.geojson"
)
DEFAULT_TIMEOUT_SEC = 10

_JAPAN_POLYGON = None


def _extract_japan_geometry(geojson_obj):
    """GeoJSON FeatureCollection / Feature / Geometry から Shapely ジオメトリを結合して返す"""
    geometries = []
    geo_type = geojson_obj.get("type")

    if geo_type == "FeatureCollection":
        for feat in geojson_obj.get("features", []):
            geom = feat.get("geometry")
            if geom:
                geometries.append(shape(geom))
    elif geo_type == "Feature":
        geom = geojson_obj.get("geometry")
        if geom:
            geometries.append(shape(geom))
    elif geo_type in ("Polygon", "MultiPolygon", "GeometryCollection"):
        geometries.append(shape(geojson_obj))

    valid_geoms = [g for g in geometries if g is not None and not g.is_empty]
    if not valid_geoms:
        raise ValueError("有効な日本ポリゴンデータが取得できませんでした")

    merged = unary_union(valid_geoms)
    if merged.is_empty:
        raise ValueError("結合後の日本ポリゴンが空です")
    return merged


def load_japan_polygon(
    local_path=LOCAL_JAPAN_GEOJSON,
    fallback_url=FALLBACK_GEOJSON_URL,
    timeout=DEFAULT_TIMEOUT_SEC,
):
    """日本の陸地ポリゴンを読み込む（ローカルファイル優先、失敗時はタイムアウト付きで遠隔取得）"""
    local_file = Path(local_path)
    if local_file.exists():
        with open(local_file, encoding="utf-8") as f:
            data = json.load(f)
        return _extract_japan_geometry(data)

    try:
        with urllib.request.urlopen(fallback_url, timeout=timeout) as resp:
            raw_text = resp.read().decode("utf-8")
        data = json.loads(raw_text)
        return _extract_japan_geometry(data)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        raise RuntimeError(f"日本ポリゴンの読み込みに失敗しました: {exc}") from exc


def get_japan_polygon(polygon_provider=None):
    """日本の国境ポリゴンを取得（初回のみキャッシュ、テスト時はプロバイダ差し替え可能）"""
    global _JAPAN_POLYGON
    if polygon_provider is not None:
        poly = polygon_provider()
        if poly is None or poly.is_empty:
            raise ValueError("日本ポリゴンが空です")
        return poly

    if _JAPAN_POLYGON is None:
        _JAPAN_POLYGON = load_japan_polygon()
    return _JAPAN_POLYGON


def reset_japan_polygon_cache():
    """テスト等からポリゴンキャッシュをリセットする"""
    global _JAPAN_POLYGON
    _JAPAN_POLYGON = None


def get_random_japan_land_coords(
    n=1,
    main_islands_only=False,
    max_attempts=50000,
    polygon=None,
):
    """日本の陸地からランダムな (緯度, 経度) のリストを返す"""
    if n < 0:
        raise ValueError("n は 0 以上を指定してください")
    if n == 0:
        return []
    if max_attempts < 1:
        raise ValueError("max_attempts は 1 以上を指定してください")

    if main_islands_only:
        min_lat, max_lat = 30.0, 45.6
        min_lon, max_lon = 129.0, 145.9
    else:
        min_lat, max_lat = 20.4, 45.6
        min_lon, max_lon = 122.9, 154.0

    japan_polygon = polygon if polygon is not None else get_japan_polygon()
    if japan_polygon is None or japan_polygon.is_empty:
        raise ValueError("日本ポリゴンが空のため座標を生成できません")

    results = []
    attempts = 0

    while len(results) < n:
        if attempts >= max_attempts:
            raise RuntimeError(
                f"指定された試行上限（{max_attempts}回）内に {n} 件の陸地座標を生成できませんでした"
            )
        attempts += 1

        lat = random.uniform(min_lat, max_lat)
        lon = random.uniform(min_lon, max_lon)

        # Shapely は (経度, 緯度) の順で指定
        if japan_polygon.contains(Point(lon, lat)):
            results.append((lat, lon))

    return results


def get_random_japan_land_point(
    main_islands_only=False,
    max_attempts=50000,
    polygon=None,
):
    """日本の陸地からランダムな (緯度, 経度) を1点返す"""
    return get_random_japan_land_coords(
        n=1,
        main_islands_only=main_islands_only,
        max_attempts=max_attempts,
        polygon=polygon,
    )[0]