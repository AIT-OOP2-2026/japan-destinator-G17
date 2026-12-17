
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
    user_name = request.form.get("user_name", "").strip()

    try:
        prefecture_id = int(request.form.get("prefecture_id", ""))
        random_lat = float(request.form.get("random_lat", ""))
        random_lon = float(request.form.get("random_lon", ""))
    except (ValueError, TypeError):
        raise ValueError("入力値が正しくありません。")

    if not user_name:
        raise ValueError("ユーザー名を入力してください。")

    if not -90 <= random_lat <= 90:
        raise ValueError("緯度は-90から90の範囲で入力してください。")

    if not -180 <= random_lon <= 180:
        raise ValueError("経度は-180から180の範囲で入力してください。")

    prefecture = Prefecture.get_or_none(
        Prefecture.id == prefecture_id
    )

    if prefecture is None:
        raise ValueError("都道府県を選択してください。")

    return user_name, prefecture, random_lat, random_lon


@japan_destinator_bp.route("/")
def list_destinations():
    destinations = (
        JapanDestinator
        .select()
        .order_by(JapanDestinator.created_at.desc())
    )

    return render_template(
        "japan_destinator_list.html",
        destinations=destinations,
    )


@japan_destinator_bp.route("/add", methods=["GET", "POST"])
def add_destination():
    prefectures = Prefecture.select().order_by(Prefecture.id)

    if request.method == "POST":
        try:
            user_name, prefecture, random_lat, random_lon = (
                get_form_data()
            )

            distance = calculate_distance_km(
                prefecture.lat,
                prefecture.lon,
                random_lat,
                random_lon,
            )

            with JapanDestinator._meta.database.atomic():
                user, _ = User.get_or_create(
                    name=user_name,
                )

                JapanDestinator.create(
                    user=user,
                    prefecture=prefecture,
                    random_lat=random_lat,
                    random_lon=random_lon,
                    distance_km=distance,
                )

            flash("登録結果を保存しました。", "success")
            return redirect(
                url_for("japan_destinator.list_destinations")
            )

        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "japan_destinator_add.html",
        prefectures=prefectures,
    )


@japan_destinator_bp.route("/<int:item_id>/edit", methods=["GET", "POST"])
def edit_destination(item_id):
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
            user_name, prefecture, random_lat, random_lon = (
                get_form_data()
            )

            distance = calculate_distance_km(
                prefecture.lat,
                prefecture.lon,
                random_lat,
                random_lon,
            )

            with JapanDestinator._meta.database.atomic():
                user, _ = User.get_or_create(
                    name=user_name,
                )

                destination.user = user
                destination.prefecture = prefecture
                destination.random_lat = random_lat
                destination.random_lon = random_lon
                destination.distance_km = distance

                destination.save()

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
