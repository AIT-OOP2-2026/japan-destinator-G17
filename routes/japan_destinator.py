from flask import (
    Blueprint,
    Response,
    redirect,
    render_template,
    request,
    url_for,
)
from peewee import PeeweeException

from models.japan_destinator import JapanDestinator
from models.prefecture import Prefecture
from models.user import User
from routes.length import haversine
from routes.random_land import get_random_japan_land_point


japan_destinator_bp = Blueprint(
    "japan_destinator",
    __name__,
    url_prefix="/japan_destinators",
)


def get_form_data() -> tuple[str, Prefecture]:
    """フォームからユーザー名と都道府県を取得する。"""
    user_name = request.form.get("user_name", "").strip()

    if not user_name:
        raise ValueError("名前を入力してください。")

    try:
        prefecture_id = int(request.form.get("prefecture_id", ""))
    except (ValueError, TypeError):
        raise ValueError("都道府県を選択してください。")

    prefecture = Prefecture.get_or_none(
        Prefecture.id == prefecture_id
    )

    if prefecture is None:
        raise ValueError("存在しない都道府県が指定されました。")

    return user_name, prefecture


def _save_destination(
    user_name: str,
    prefecture: Prefecture,
    lat: float,
    lon: float,
) -> None:
    """登録結果を新規保存する。"""
    distance = haversine(
        prefecture.lat,
        prefecture.lon,
        lat,
        lon,
    )

    with JapanDestinator._meta.database.atomic():
        user, _ = User.get_or_create(name=user_name)

        JapanDestinator.create(
            user=user,
            prefecture=prefecture,
            random_lat=lat,
            random_lon=lon,
            distance_km=distance,
        )


def _update_destination(
    destination: JapanDestinator,
    user_name: str,
    prefecture: Prefecture,
) -> None:
    """登録結果を編集する。ランダム座標は変更しない。"""
    distance = haversine(
        prefecture.lat,
        prefecture.lon,
        destination.random_lat,
        destination.random_lon,
    )

    with JapanDestinator._meta.database.atomic():
        user, _ = User.get_or_create(name=user_name)

        destination.user = user
        destination.prefecture = prefecture
        destination.distance_km = distance

        destination.save(
            only=[
                JapanDestinator.user,
                JapanDestinator.prefecture,
                JapanDestinator.distance_km,
            ]
        )


@japan_destinator_bp.route("/")
def list() -> str:
    """登録結果一覧を表示する。"""
    destinations = (
        JapanDestinator
        .select(
            JapanDestinator,
            User,
            Prefecture,
        )
        .join(User)
        .switch(JapanDestinator)
        .join(Prefecture)
        .order_by(JapanDestinator.created_at.desc())
    )

    return render_template(
        "japan_destinator_list.html",
        destinations=destinations,
    )


@japan_destinator_bp.route("/add", methods=["GET", "POST"])
def add() -> str | Response | tuple[str, int]:
    """ランダム地点を生成して登録結果を追加する。"""
    prefectures = Prefecture.select().order_by(Prefecture.id)

    if request.method == "POST":
        try:
            user_name, prefecture = get_form_data()
        except ValueError as error:
            return (
                render_template(
                    "japan_destinator_add.html",
                    prefectures=prefectures,
                    error=str(error),
                    form_data=request.form,
                ),
                400,
            )

        try:
            lat, lon = get_random_japan_land_point()
        except (RuntimeError, ValueError, OSError) as error:
            return (
                render_template(
                    "japan_destinator_add.html",
                    prefectures=prefectures,
                    error=f"ランダム地点の生成に失敗しました: {error}",
                    form_data=request.form,
                ),
                500,
            )

        try:
            _save_destination(
                user_name,
                prefecture,
                lat,
                lon,
            )
        except PeeweeException:
            return (
                render_template(
                    "japan_destinator_add.html",
                    prefectures=prefectures,
                    error="登録結果の保存に失敗しました。",
                    form_data=request.form,
                ),
                500,
            )

        return redirect(url_for("japan_destinator.list"))

    return render_template(
        "japan_destinator_add.html",
        prefectures=prefectures,
        form_data={},
    )


@japan_destinator_bp.route(
    "/edit/<int:japan_destinator_id>",
    methods=["GET", "POST"],
)
def edit(
    japan_destinator_id: int,
) -> str | Response | tuple[str, int]:
    """登録結果を編集する。"""
    destination = JapanDestinator.get_or_none(
        JapanDestinator.id == japan_destinator_id
    )

    if destination is None:
        return redirect(url_for("japan_destinator.list"))

    prefectures = Prefecture.select().order_by(Prefecture.id)

    if request.method == "POST":
        try:
            user_name, prefecture = get_form_data()
        except ValueError as error:
            return (
                render_template(
                    "japan_destinator_edit.html",
                    destination=destination,
                    prefectures=prefectures,
                    error=str(error),
                    form_data=request.form,
                ),
                400,
            )

        try:
            _update_destination(
                destination,
                user_name,
                prefecture,
            )
        except PeeweeException:
            return (
                render_template(
                    "japan_destinator_edit.html",
                    destination=destination,
                    prefectures=prefectures,
                    error="登録結果の更新に失敗しました。",
                    form_data=request.form,
                ),
                500,
            )

        return redirect(url_for("japan_destinator.list"))

    return render_template(
        "japan_destinator_edit.html",
        destination=destination,
        prefectures=prefectures,
        form_data={},
    )
