from .user import user_bp
from .product import product_bp
from .order import order_bp
from .japan_destinator import japan_destinator_bp

# Blueprintをリストとしてまとめる
blueprints = [
  user_bp,
  product_bp,
  order_bp,
  japan_destinator_bp
]
