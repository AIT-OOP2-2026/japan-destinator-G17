import json
from pathlib import Path
from typing import Any

from peewee import CharField, FloatField, Model

from .db import db

DEFAULT_PREFECTURES_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "prefectures.json"
)


class Prefecture(Model):
    name = CharField(unique=True)
    capital = CharField()
    lat = FloatField()
    lon = FloatField()

    class Meta:
        database = db


def _load_prefecture_entries(path: Path) -> list[tuple[str, dict[str, Any]]]:
    with path.open(encoding="utf-8") as file:
        data = json.load(file)

    entries: list[tuple[str, dict[str, Any]]] = []
    for name, info in data.items():
        # JSON 内の注釈エントリは都道府県レコードではないため除外する
        if name == "_comment" or not isinstance(info, dict):
            continue
        entries.append((name, info))
    return entries


def seed_prefectures(path: Path = DEFAULT_PREFECTURES_PATH) -> None:
    for name, info in _load_prefecture_entries(path):
        Prefecture.get_or_create(
            name=name,
            defaults={
                "capital": info["capital"],
                "lat": float(info["lat"]),
                "lon": float(info["lon"]),
            },
        )