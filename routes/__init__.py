from .prefecture import prefecture_bp
from .user import user_bp
from .product import product_bp
from .order import order_bp

# Blueprintをリストとしてまとめる
blueprints = [
  prefecture_bp,
  user_bp,
  product_bp,
  order_bp,
]
