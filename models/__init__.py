# 担当: B（ユーザーと全体）
# Author: k20073kk

from .db import db
from .user import User


# アプリで使用するモデルをまとめて管理する
MODELS = [
    User,
]


# モデルを共通DBに登録し、必要なテーブルを作成する
def initialize_database() -> None:
    db.connect()
    db.create_tables(MODELS, safe=True)
    db.close()
