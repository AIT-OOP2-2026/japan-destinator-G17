from datetime import datetime
from peewee import CharField, DateTimeField, FloatField, Model
from .db import db


class JapanDestinator(Model):
    """Japan_Destinator (JD): ユーザー・選択都道府県・ランダム国内座標・直線距離の記録"""

    user_name = CharField()
    prefecture = CharField()
    random_lat = FloatField()
    random_lon = FloatField()
    distance_km = FloatField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db