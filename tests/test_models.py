from datetime import datetime

from models import Order, Product, User


# ユーザーを保存すると名前と年齢で取得できる
def test_user_can_be_saved_and_fetched():
    User.create(name="Alice", age=20)

    user = User.get(User.name == "Alice")
    assert user.age == 20


# ユーザーの注文一覧を backref でたどれる
def test_user_orders_via_backref():
    alice = User.create(name="Alice", age=20)
    apple = Product.create(name="りんご", price=150)

    Order.create(user=alice, product=apple, order_date=datetime(2026, 1, 1))

    assert [order.product.name for order in alice.orders] == ["りんご"]
