import json
import random
from pathlib import Path
from collections.abc import Callable
from typing import Any

from shapely.geometry import Point, shape
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

BASE_DIR = Path(__file__).resolve().parent.parent
LOCAL_JAPAN_GEOJSON = BASE_DIR / "data" / "japan_land.geojson"
JAPAN_LAT_BOUNDS = (20.4, 45.6)
JAPAN_LON_BOUNDS = (122.9, 154.0)
DEFAULT_MAX_ATTEMPTS = 50000

_JAPAN_POLYGON: BaseGeometry | None = None


def _extract_japan_geometry(geojson_obj: dict[str, Any]) -> BaseGeometry:
    geometries: list[BaseGeometry] = []
    geo_type = geojson_obj.get("type")

    if geo_type == "FeatureCollection":
        for feat in geojson_obj.get("features", []):
            if isinstance(feat, dict):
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

    # 複数ポリゴンを1つの陸地ジオメトリへまとめて含まれるかどうかの判定を単純化する
    merged = unary_union(valid_geoms)
    if merged.is_empty:
        raise ValueError("結合後の日本ポリゴンが空です")
    return merged


def load_japan_polygon(local_path: Path = LOCAL_JAPAN_GEOJSON) -> BaseGeometry:
    local_file = Path(local_path)
    if not local_file.exists():
        raise FileNotFoundError(f"地図データが見つかりません: {local_file}")

    try:
        with local_file.open(encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise TypeError("GeoJSON の形式が不正です")
        return _extract_japan_geometry(data)
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        raise RuntimeError(f"日本ポリゴンの読み込みに失敗しました: {exc}") from exc


def get_japan_polygon(
    polygon_provider: Callable[[], BaseGeometry | None] | None = None,
) -> BaseGeometry:
    global _JAPAN_POLYGON
    if polygon_provider is not None:
        poly = polygon_provider()
        if poly is None or poly.is_empty:
            raise ValueError("日本ポリゴンが空です")
        return poly

    if _JAPAN_POLYGON is None:
        _JAPAN_POLYGON = load_japan_polygon()
    return _JAPAN_POLYGON


def reset_japan_polygon_cache() -> None:
    global _JAPAN_POLYGON
    _JAPAN_POLYGON = None


def get_random_japan_land_point(
    max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    polygon: BaseGeometry | None = None,
) -> tuple[float, float]:
    if max_attempts < 1:
        raise ValueError("max_attempts は 1 以上を指定してください")

    japan_polygon = polygon if polygon is not None else get_japan_polygon()
    if japan_polygon is None or japan_polygon.is_empty:
        raise ValueError("日本ポリゴンが空のため座標を生成できません")

    min_lat, max_lat = JAPAN_LAT_BOUNDS
    min_lon, max_lon = JAPAN_LON_BOUNDS

    # 狭い島嶼ポリゴンなど当たりにくいケースで無限ループしないよう試行回数を制限する
    for _ in range(max_attempts):
        lat = random.uniform(min_lat, max_lat)
        lon = random.uniform(min_lon, max_lon)

        # Shapely の contains は (経度, 緯度) 順で評価するため入れ替えて渡す
        if japan_polygon.contains(Point(lon, lat)):
            return (lat, lon)

    raise RuntimeError(
        f"指定された試行上限（{max_attempts}回）内に陸地座標を生成できませんでした"
    )