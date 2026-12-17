# 担当: B（ユーザーと全体）
# Author: k20073kk

from .prefecture import prefecture_bp
from .user import user_bp


# アプリで使用するBlueprintをまとめて管理する
blueprints = [
    prefecture_bp,
    user_bp,
]
