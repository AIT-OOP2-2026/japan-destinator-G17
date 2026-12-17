
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from models.japan_destinator import JapanDestinator
from models.prefecture import Prefecture
from models.user import User
from services.destination_service import calculate_distance_km


japan_destinator_bp = Blueprint(
    "japan_destinator",
    __name__,
    url_prefix="/japan-destinators",
)


def get_form_data():
    """フォームから登録・編集用の値を取得する。"""
    try:
        user_id = int(request.form.get("user_id", ""))
        prefecture_id = int(request.form.get("prefecture_id", ""))
        random_lat = float(request.form.get("random_lat", ""))
        random_lon = float(request.form.get("random_lon", ""))
    except (ValueError, TypeError):
        raise ValueError("入力値が正しくありません。")

    user = User.get_or_none(User.id == user_id)

    if user is None:
        raise ValueError("ユーザーを選択してください。")

    prefecture = Prefecture.get_or_none(
        Prefecture.id == prefecture_id
    )

    if prefecture is None:
        raise ValueError("都道府県を選択してください。")

    if not -90 <= random_lat <= 90:
        raise ValueError("緯度は-90から90の範囲で入力してください。")

    if not -180 <= random_lon <= 180:
        raise ValueError("経度は-180から180の範囲で入力してください。")

    return user, prefecture, random_lat, random_lon


def _save_destination(destination=None):
    """登録・編集の共通保存処理。"""
    user, prefecture, random_lat, random_lon = get_form_data()

    distance = calculate_distance_km(
        prefecture.lat,
        prefecture.lon,
        random_lat,
        random_lon,
    )

    with JapanDestinator._meta.database.atomic():
        if destination is None:
            JapanDestinator.create(
                user=user,
                prefecture=prefecture,
                random_lat=random_lat,
                random_lon=random_lon,
                distance_km=distance,
            )
        else:
            destination.user = user
            destination.prefecture = prefecture
            destination.random_lat = random_lat
            destination.random_lon = random_lon
            destination.distance_km = distance
            destination.save()


@japan_destinator_bp.route("/add", methods=["GET", "POST"])
def add_destination():
    users = User.select().order_by(User.id)
    prefectures = Prefecture.select().order_by(Prefecture.id)

    if request.method == "POST":
        try:
            _save_destination()

            flash("登録結果を保存しました。", "success")
            return redirect(
                url_for("japan_destinator.list_destinations")
            )

        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "japan_destinator_add.html",
        users=users,
        prefectures=prefectures,
    )

@japan_destinator_bp.route(
    "/<int:item_id>/edit",
    methods=["GET", "POST"],
)
def edit_destination(item_id):
    destination = JapanDestinator.get_or_none(
        JapanDestinator.id == item_id
    )

    if destination is None:
        flash("指定された登録結果が見つかりません。", "error")
        return redirect(
            url_for("japan_destinator.list_destinations")
        )

    users = User.select().order_by(User.id)
    prefectures = Prefecture.select().order_by(Prefecture.id)

    if request.method == "POST":
        try:
            _save_destination(destination)

            flash("登録結果を更新しました。", "success")
            return redirect(
                url_for("japan_destinator.list_destinations")
            )

        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "japan_destinator_edit.html",
        destination=destination,
        users=users,
        prefectures=prefectures,
    )

def edit_destination(item_id):
    """登録結果を編集する。"""
    destination = JapanDestinator.get_or_none(
        JapanDestinator.id == item_id
    )

    if destination is None:
        flash("指定された登録結果が見つかりません。", "error")
        return redirect(
            url_for("japan_destinator.list_destinations")
        )

    prefectures = Prefecture.select().order_by(Prefecture.id)

    if request.method == "POST":
        try:
            _save_destination(destination)

            flash("登録結果を更新しました。", "success")
            return redirect(
                url_for("japan_destinator.list_destinations")
            )

        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "japan_destinator_edit.html",
        destination=destination,
        prefectures=prefectures,
    )
