from datetime import datetime
from peewee import DateTimeField, FloatField, ForeignKeyField, Model
from .db import db
from .prefecture import Prefecture
from .user import User


class JapanDestinator(Model):
    """Japan_Destinator (JD): ユーザー・選択都道府県・ランダム国内座標・直線距離の記録"""

    user = ForeignKeyField(User, backref="destinations", on_delete="CASCADE")
    prefecture = ForeignKeyField(Prefecture, backref="destinations", on_delete="CASCADE")
    random_lat = FloatField()
    random_lon = FloatField()
    distance_km = FloatField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db