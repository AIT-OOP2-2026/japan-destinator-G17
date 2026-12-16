from peewee import CharField, FloatField, Model
from .db import db


class Prefecture(Model):
    name = CharField(unique=True)
    capital = CharField(null=True)
    lat = FloatField()
    lon = FloatField()

    class Meta:
        database = db