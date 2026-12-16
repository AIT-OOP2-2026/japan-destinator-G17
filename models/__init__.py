from .db import db
from .japan_destinator import JapanDestinator
from .prefecture import Prefecture
from .user import User

MODELS = [
    User,
    Prefecture,
    JapanDestinator,
]


def initialize_database():
    db.connect(reuse_if_open=True)
    db.create_tables(MODELS, safe=True)
    db.close()