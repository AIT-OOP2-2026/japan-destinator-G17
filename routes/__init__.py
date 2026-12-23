# 担当: B（ユーザーと全体）
# Author: k20073kk

from .prefecture import prefecture_bp
from .user import user_bp
from .japan_destinator import japan_destinator_bp


# アプリで使用するBlueprintをまとめて管理する
blueprints = [
  prefecture_bp,
  user_bp,
  japan_destinator_bp
]
