from .db import db
from .JD import JD

# 管理するモデル一覧
MODELS = [
    JD,
]


def initialize_database():
    """テーブルが存在しない場合は作成する"""
    db.connect(reuse_if_open=True)
    db.create_tables(MODELS, safe=True)
    db.close()