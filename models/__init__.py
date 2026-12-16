from .db import db
from .japan_destinator import JapanDestinator
from .order import Order
from .prefecture import Prefecture
from .product import Product
from .user import User

MODELS = [
    User,
    Product,
    Order,
    Prefecture,
    JapanDestinator,
]


def initialize_database():
    db.connect(reuse_if_open=True)
    db.create_tables(MODELS, safe=True)
    db.close()