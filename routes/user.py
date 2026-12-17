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
        