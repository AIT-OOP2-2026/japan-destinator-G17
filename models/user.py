# 担当: B（ユーザーと全体）
# Author: k20073kk

from peewee import Model, CharField
from .db import db


# ユーザー情報を管理するモデル
class User(Model):
    name = CharField(unique=True)

    # 共通のデータベース接続を使用する
    class Meta:
        database = db