from .db import db
from .user import User
from .product import Product
from .order import Order
from .japan_destinator import JapanDestinator

MODELS = [
    User,
    Product,
    Order,
    JapanDestinator,
]


def initialize_database():
    db.connect(reuse_if_open=True)
    db.create_tables(MODELS, safe=True)
    db.close()