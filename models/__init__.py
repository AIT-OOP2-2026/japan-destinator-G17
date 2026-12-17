# 担当: B（ユーザーと全体）
# Author: k20073kk

from .db import db
from .japan_destinator import JapanDestinator
from .prefecture import Prefecture, seed_prefectures
from .user import User


# アプリで使用するモデルをまとめて管理する
MODELS = [
    User,
    Prefecture,
    JapanDestinator,
]


# モデルを共通DBに登録し、必要なテーブルと初期データを作成する
def initialize_database() -> None:
    db.connect(reuse_if_open=True)
    db.create_tables(MODELS, safe=True)
    seed_prefectures()
    db.close()
