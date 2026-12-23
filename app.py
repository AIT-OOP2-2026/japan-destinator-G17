from flask import Flask, render_template
from models import initialize_database
from routes import blueprints
from routes.stats import (
    get_distance_histogram,
    get_prefecture_stats,
    get_user_max_distances,
)

app = Flask(__name__)

initialize_database()

for blueprint in blueprints:
    app.register_blueprint(blueprint)


@app.route("/")
def index() -> str:
    hist_error = None
    try:
        hist_labels, hist_counts = get_distance_histogram()
    except ValueError:
        hist_labels, hist_counts = [], []
        hist_error = "距離ヒストグラムを集計できませんでした。"

    user_max_error = None
    try:
        user_max_labels, user_max_values = get_user_max_distances()
    except ValueError:
        user_max_labels, user_max_values = [], []
        user_max_error = "ユーザーごとの最長距離を集計できませんでした。"

    pref_error = None
    try:
        pref_avg_labels, pref_avg_values, pref_counts = get_prefecture_stats()
    except ValueError:
        pref_avg_labels, pref_avg_values, pref_counts = [], [], []
        pref_error = "都道府県ごとの集計に失敗しました。"

    pref_rows = [
        {
            "label": label,
            "avg_distance": avg_distance,
            "count": count,
        }
        for label, avg_distance, count in zip(
            pref_avg_labels,
            pref_avg_values,
            pref_counts,
        )
    ]
    return render_template(
        "index.html",
        hist_labels=hist_labels,
        hist_counts=hist_counts,
        hist_error=hist_error,
        user_max_labels=user_max_labels,
        user_max_values=user_max_values,
        user_max_error=user_max_error,
        pref_avg_labels=pref_avg_labels,
        pref_avg_values=pref_avg_values,
        pref_rows=pref_rows,
        pref_error=pref_error,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)