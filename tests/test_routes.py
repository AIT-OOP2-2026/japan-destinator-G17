from datetime import datetime

import pytest

from models import Order, Product, User


# 各ページが表示できる
@pytest.mark.parametrize(
    "path",
    ["/", "/users/", "/users/add", "/products/", "/products/add", "/orders/", "/orders/add"],
)
def test_pages_render(client, path):
    assert client.get(path).status_code == 200


# ユーザーを追加すると一覧に表示される
def test_add_user_shows_in_list(client):
    response = client.post("/users/add", data={"name": "Alice", "age": "20"}, follow_redirects=True)

    assert "Alice" in response.text
    assert User.get(User.name == "Alice").age == 20


# ユーザーを編集すると内容が更新される
def test_edit_user_updates_fields(client):
    user = User.create(name="Alice", age=20)

    client.post(f"/users/edit/{user.id}", data={"name": "Bob", "age": "30"})

    updated = User.get_by_id(user.id)
    assert (updated.name, updated.age) == ("Bob", 30)


# 存在しないユーザーの編集は一覧に戻る
def test_edit_missing_user_redirects_to_list(client):
    response = client.get("/users/edit/999")

    assert response.status_code == 302
    assert response.headers["Location"] == "/users/"


# 製品を追加すると一覧に表示される
def test_add_product_shows_in_list(client):
    response = client.post("/products/add", data={"name": "りんご", "price": "150"}, follow_redirects=True)

    assert "りんご" in response.text
    assert Product.get(Product.name == "りんご").price == 150


# 製品を編集すると内容が更新される
def test_edit_product_updates_fields(client):
    product = Product.create(name="りんご", price=150)

    client.post(f"/products/edit/{product.id}", data={"name": "みかん", "price": "80"})

    updated = Product.get_by_id(product.id)
    assert (updated.name, updated.price) == ("みかん", 80)


# 注文を追加すると一覧にユーザーと製品が表示される
def test_add_order_shows_user_and_product(client):
    user = User.create(name="Alice", age=20)
    product = Product.create(name="りんご", price=150)

    response = client.post(
        "/orders/add",
        data={"user_id": user.id, "product_id": product.id},
        follow_redirects=True,
    )

    assert "Alice" in response.text
    assert "りんご" in response.text
    assert Order.select().count() == 1


# 注文を編集すると製品が差し替わる
def test_edit_order_replaces_product(client):
    user = User.create(name="Alice", age=20)
    apple = Product.create(name="りんご", price=150)
    orange = Product.create(name="みかん", price=80)
    order = Order.create(user=user, product=apple, order_date=datetime(2026, 1, 1))

    client.post(f"/orders/edit/{order.id}", data={"user_id": user.id, "product_id": orange.id})

    assert Order.get_by_id(order.id).product.name == "みかん"
