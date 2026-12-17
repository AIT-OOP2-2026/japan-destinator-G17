import json
import random
from pathlib import Path
from typing import Any, Callable

from shapely.geometry import Point, shape
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

BASE_DIR = Path(__file__).resolve().parent.parent
LOCAL_JAPAN_GEOJSON = BASE_DIR / "data" / "japan_land.geojson"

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
            raise ValueError("GeoJSON の形式が不正です")
        return _extract_japan_geometry(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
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


def _coordinate_bounds(main_islands_only: bool) -> tuple[float, float, float, float]:
    if main_islands_only:
        return 30.0, 45.6, 129.0, 145.9
    return 20.4, 45.6, 122.9, 154.0


def get_random_japan_land_coords(
    n: int = 1,
    main_islands_only: bool = False,
    max_attempts: int = 50000,
    polygon: BaseGeometry | None = None,
) -> list[tuple[float, float]]:
    if n < 0:
        raise ValueError("n は 0 以上を指定してください")
    if n == 0:
        return []
    if max_attempts < 1:
        raise ValueError("max_attempts は 1 以上を指定してください")

    min_lat, max_lat, min_lon, max_lon = _coordinate_bounds(main_islands_only)

    japan_polygon = polygon if polygon is not None else get_japan_polygon()
    if japan_polygon is None or japan_polygon.is_empty:
        raise ValueError("日本ポリゴンが空のため座標を生成できません")

    results: list[tuple[float, float]] = []
    attempts = 0

    while len(results) < n:
        if attempts >= max_attempts:
            raise RuntimeError(
                f"指定された試行上限（{max_attempts}回）内に {n} 件の陸地座標を生成できませんでした"
            )
        attempts += 1

        lat = random.uniform(min_lat, max_lat)
        lon = random.uniform(min_lon, max_lon)

        # Shapely の contains は (経度, 緯度) 順で評価するため入れ替えて渡す
        if japan_polygon.contains(Point(lon, lat)):
            results.append((lat, lon))

    return results


def get_random_japan_land_point(
    main_islands_only: bool = False,
    max_attempts: int = 50000,
    polygon: BaseGeometry | None = None,
) -> tuple[float, float]:
    return get_random_japan_land_coords(
        n=1,
        main_islands_only=main_islands_only,
        max_attempts=max_attempts,
        polygon=polygon,
    )[0]