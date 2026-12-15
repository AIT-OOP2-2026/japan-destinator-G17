from datetime import datetime
from peewee import CharField, DateTimeField, FloatField, Model
from .db import db


class JD(Model):
    # ユーザー名
    user_name = CharField()
    # 都道府県名
    prefecture = CharField()
    # 日本国内のランダム座標（緯度・経度）
    random_lat = FloatField()
    random_lon = FloatField()
    # 都道府県庁所在地からランダム座標までの直線距離 (km)
    distance_km = FloatField()
    # 登録日時
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db