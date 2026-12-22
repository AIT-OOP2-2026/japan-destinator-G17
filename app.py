from flask import Flask, render_template
from models import initialize_database
from routes import blueprints
from routes.stats import (
    get_distance_histogram,
    get_prefecture_avg_distances,
    get_user_max_distances,
)

app = Flask(__name__)

initialize_database()

for blueprint in blueprints:
    app.register_blueprint(blueprint)


@app.route("/")
def index() -> str:
    hist_labels, hist_counts = get_distance_histogram()
    user_max_labels, user_max_values = get_user_max_distances()
    pref_avg_labels, pref_avg_values = get_prefecture_avg_distances()
    return render_template(
        "index.html",
        hist_labels=hist_labels,
        hist_counts=hist_counts,
        user_max_labels=user_max_labels,
        user_max_values=user_max_values,
        pref_avg_labels=pref_avg_labels,
        pref_avg_values=pref_avg_values,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)