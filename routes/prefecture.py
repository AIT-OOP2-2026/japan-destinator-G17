from flask import Blueprint, render_template

from models import Prefecture

prefecture_bp = Blueprint("prefecture", __name__, url_prefix="/prefectures")


@prefecture_bp.route("/")
def list_prefectures() -> str:
    prefectures = list(Prefecture.select().order_by(Prefecture.id))
    return render_template("prefecture_list.html", prefectures=prefectures)