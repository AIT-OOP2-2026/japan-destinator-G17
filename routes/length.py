import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PREFECTURES_PATH = BASE_DIR / "data" / "prefectures.json"


def load_prefectures(json_path=PREFECTURES_PATH):
    """_comment を除いた47都道府県データを読み込む"""
    with open(json_path, encoding="utf-8") as f:
        raw_data = json.load(f)

    return {
        pref: info
        for pref, info in raw_data.items()
        if pref != "_comment" and isinstance(info, dict)
    }


def get_prefecture_coords(prefecture_name, prefectures_data=None):
    """指定した都道府県の県庁所在地 (lat, lon) を返す"""
    data = prefectures_data if prefectures_data is not None else load_prefectures()
    if prefecture_name not in data:
        raise ValueError(f"未対応の都道府県です: {prefecture_name}")

    info = data[prefecture_name]
    return float(info["lat"]), float(info["lon"])


def haversine(lat1, lon1, lat2, lon2):
    """2点間の直線距離 (km) をHaversineの公式で求める"""
    R = 6371.0

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def calc_distance_from_prefecture(
    prefecture_name, target_lat, target_lon, prefectures_data=None
):
    """選択された都道府県庁所在地から指定座標までの直線距離 (km) を返す"""
    pref_lat, pref_lon = get_prefecture_coords(prefecture_name, prefectures_data)
    return haversine(pref_lat, pref_lon, target_lat, target_lon)