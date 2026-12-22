from flask import Flask, render_template
from models import initialize_database
from routes import blueprints
from routes.stats import get_distance_histogram

app = Flask(__name__)

initialize_database()

for blueprint in blueprints:
    app.register_blueprint(blueprint)


@app.route("/")
def index() -> str:
    hist_labels, hist_counts = get_distance_histogram(step_km=200)
    return render_template(
        "index.html",
        hist_labels=hist_labels,
        hist_counts=hist_counts,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)