# 担当: B（ユーザーと全体）
# Author: k20073kk

# 単体テスト実行: python -m pytest tests/test_user.py -v
# 全テスト実行: python -m pytest tests

import pytest
from peewee import IntegrityError

from models.user import User


# ユーザー名を正常に登録できる
def test_create_user(test_db):
    User.create(name="田中")

    assert User.select().count() == 1


# 登録したユーザー名を取得できる
def test_get_user_name(test_db):
    User.create(name="田中")

    user = User.get(User.name == "田中")

    assert user.name == "田中"


# 同じユーザー名を重複して登録できない
def test_duplicate_user_name(test_db):
    User.create(name="田中")

    with pytest.raises(IntegrityError):
        User.create(name="田中")


# ユーザー登録時にIDが自動生成される
def test_user_id_auto_increment(test_db):
    user = User.create(name="田中")

    assert user.id is not None


# ホーム画面を正常に表示でき、3つの一覧へのリンクが含まれる
def test_index_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Japan Destinator" in response.text
    assert "/users/" in response.text
    assert "/prefectures/" in response.text
    assert "/japan_destinators/" in response.text


# ユーザー一覧画面を正常に表示できる
def test_user_list_page(client):
    response = client.get("/users/")

    assert response.status_code == 200


# ユーザー登録画面を正常に表示できる
def test_user_add_page(client):
    response = client.get("/users/add")

    assert response.status_code == 200


# ユーザー編集画面に現在の名前が表示される
def test_user_edit_page(client):
    user = User.create(name="田中")

    response = client.get(f"/users/edit/{user.id}")

    assert response.status_code == 200
    assert "田中" in response.text


# 正しい名前でユーザーを登録できる
def test_add_user(client):
    response = client.post(
        "/users/add",
        data={"name": "田中"},
    )

    assert response.status_code == 302
    assert User.get(User.name == "田中").name == "田中"


# 名前が空欄の場合は登録を拒否する
def test_add_user_empty_name(client):
    response = client.post(
        "/users/add",
        data={"name": ""},
    )

    assert response.status_code == 400
    assert "ユーザー名を入力してください" in response.text
    assert User.select().count() == 0


# 空白だけの名前は登録できない
def test_add_user_whitespace_name(client):
    response = client.post(
        "/users/add",
        data={"name": "   "},
    )

    assert response.status_code == 400
    assert User.select().count() == 0


# 重複したユーザー名は登録できない
def test_add_duplicate_user(client):
    User.create(name="田中")

    response = client.post(
        "/users/add",
        data={"name": "田中"},
    )

    assert response.status_code == 400
    assert "このユーザー名は既に登録されています" in response.text
    assert User.select().count() == 1


# ユーザー名を正常に編集できる
def test_edit_user(client):
    user = User.create(name="田中")

    response = client.post(
        f"/users/edit/{user.id}",
        data={"name": "佐藤"},
    )

    assert response.status_code == 302
    assert User.get_by_id(user.id).name == "佐藤"


# 名前が空欄の場合は編集を拒否する
def test_edit_user_empty_name(client):
    user = User.create(name="田中")

    response = client.post(
        f"/users/edit/{user.id}",
        data={"name": ""},
    )

    assert response.status_code == 400
    assert "ユーザー名を入力してください" in response.text
    assert User.get_by_id(user.id).name == "田中"


# 他のユーザーと同じ名前には変更できない
def test_edit_duplicate_user(client):
    user = User.create(name="田中")
    User.create(name="佐藤")

    response = client.post(
        f"/users/edit/{user.id}",
        data={"name": "佐藤"},
    )

    assert response.status_code == 400
    assert "このユーザー名は既に登録されています" in response.text
    assert User.get_by_id(user.id).name == "田中"


# 存在しないユーザーIDの編集は一覧へ戻る
def test_edit_missing_user(client):
    response = client.get("/users/edit/999")

    assert response.status_code == 302
    assert response.headers["Location"] == "/users/"


# ユーザーが0件の場合は、未登録メッセージを表示する
def test_user_list_empty(client):
    response = client.get("/users/")

    assert response.status_code == 200
    assert "まだ登録がありません" in response.text


# ユーザー一覧に登録済みの名前が表示される
def test_user_list_shows_names(client):
    User.create(name="田中")
    User.create(name="佐藤")

    response = client.get("/users/")

    assert response.status_code == 200
    assert "田中" in response.text
    assert "佐藤" in response.text


# 編集時に空白だけの名前を入力するとエラーになる
def test_edit_user_whitespace_name(client):
    user = User.create(name="田中")

    response = client.post(
        f"/users/edit/{user.id}",
        data={"name": "   "},
    )

    assert response.status_code == 400
    assert "ユーザー名を入力してください" in response.text
    assert User.get_by_id(user.id).name == "田中"


# 存在しないユーザーIDにPOSTした場合は一覧へ戻る
def test_edit_missing_user_post(client):
    response = client.post(
        "/users/edit/999",
        data={"name": "佐藤"},
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/users/"
    assert User.select().count() == 0
