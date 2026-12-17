# 担当: B（ユーザーと全体）
# Author: k20073kk

from flask import Blueprint, redirect, render_template, request, url_for
from peewee import IntegrityError

from models import User


# ユーザーの一覧表示・登録・編集を管理するBlueprint
user_bp = Blueprint("user", __name__, url_prefix="/users")


# 登録されているユーザーを一覧画面に表示する
@user_bp.route("/")
def list():
    users = User.select()
    return render_template("user_list.html", title="ユーザー一覧", items=users)


# 新しいユーザーを登録し、入力エラーがあれば登録画面に表示する
@user_bp.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        name = request.form.get("name", "").strip()

        # 空白だけの名前も登録できないようにする
        if not name:
            return render_template(
                "user_add.html",
                error="ユーザー名を入力してください",
                name=name,
            ), 400

        # DBの一意制約を利用し、同じ名前の重複登録を防ぐ
        try:
            User.create(name=name)
        except IntegrityError:
            return render_template(
                "user_add.html",
                error="このユーザー名は既に登録されています",
                name=name,
            ), 400

        return redirect(url_for("user.list"))
    
    return render_template("user_add.html")

# 既存ユーザーの名前を編集し、入力エラーがあれば編集画面に表示する
@user_bp.route("/edit/<int:user_id>", methods=["GET", "POST"])
def edit(user_id: int):
    user = User.get_or_none(User.id == user_id)

    # 存在しないIDで500エラーを発生させないため、一覧へ戻す
    if user is None:
        return redirect(url_for("user.list"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()

        # 空白だけの名前も保存できないようにする
        if not name:
            return render_template(
                "user_edit.html",
                user=user,
                error="ユーザー名を入力してください",
                name=name,
            ), 400

        user.name = name

        # 他のユーザーと同じ名前への変更を防ぐ
        try:
            user.save()
        except IntegrityError:
            return render_template(
                "user_edit.html",
                user=user,
                error="このユーザー名は既に登録されています",
                name=name,
            ), 400

        # 更新後の二重送信を防ぐため、一覧へ移動する
        return redirect(url_for("user.list"))

    return render_template("user_edit.html", user=user)