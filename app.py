"""
Shoe Size Prediction Web Application

Flask web app serving a Linear Regression model that predicts
shoe size (EU) from a person's height (cm).
"""

from io import StringIO

import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    median_absolute_error,
    r2_score,
)

# ── Configuration ────────────────────────────────────────────

HEIGHT_MIN = 100
HEIGHT_MAX = 220
TEST_SIZE = 0.35
RANDOM_STATE = 42

# ── Dataset ──────────────────────────────────────────────────
# Height (cm) and Shoe Size (EU) pairs.
# Embedded so the app runs without an external file dependency.

DATASET_CSV = """\
150,36
151,36
152,37
153,37
154,37
155,38
156,38
157,38
158,38
159,39
160,39
161,39
162,40
163,40
164,40
165,41
166,41
167,41
168,42
169,42
170,42
171,42
172,43
173,43
174,43
175,44
176,44
177,44
178,44
179,45
180,45
155,37
158,38
161,39
164,40
167,41
170,42
173,43
176,44
153,37
156,38
159,39
162,40
165,41
168,42
171,43
174,43
177,44
180,45
152,37
157,38
160,39
163,40
166,41
169,42
172,43
175,44
178,44
151,36
154,37
159,38
162,39
165,40
168,41
171,42
174,43
177,44
180,45
150,36
155,38
160,39
163,40
167,41
170,42
173,43
176,44
179,45"""


# ── Data & Model ─────────────────────────────────────────────


def _load_data() -> pd.DataFrame:
    """Parse the embedded CSV into a DataFrame."""
    return pd.read_csv(
        StringIO(DATASET_CSV),
        header=None,
        names=["height", "shoe_size"],
    )


def _train_model() -> dict:
    """
    Train a LinearRegression model on the embedded dataset.

    Returns a dict with the trained model and all data needed
    by the templates and API.
    """
    data = _load_data()

    x = data["height"].values.reshape(-1, 1)
    y = data["shoe_size"].values.reshape(-1, 1)

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )

    regressor = LinearRegression()
    regressor.fit(x_train, y_train)

    y_pred = regressor.predict(x_test)

    coef = round(float(regressor.coef_[0][0]), 4)
    intercept = round(float(regressor.intercept_[0]), 4)

    return {
        "model": regressor,
        "coef": coef,
        "intercept": intercept,
        "equation": f"Y = {coef}X + {intercept}",
        "metrics": {
            "mae": round(float(mean_absolute_error(y_test, y_pred)), 4),
            "mse": round(float(mean_squared_error(y_test, y_pred)), 4),
            "median_ae": round(float(median_absolute_error(y_test, y_pred)), 4),
            "r2": round(float(r2_score(y_test, y_pred)), 4),
            "score": round(float(regressor.score(x_test, y_test)), 4),
        },
        "comparison": sorted(
            [
                {
                    "height": float(x_test[i][0]),
                    "actual": float(y_test[i][0]),
                    "predicted": round(float(y_pred[i][0])),
                }
                for i in range(len(x_test))
            ],
            key=lambda row: row["height"],
        ),
        "scatter": {
            "heights": data["height"].tolist(),
            "sizes": data["shoe_size"].tolist(),
        },
    }


# ── App Setup ────────────────────────────────────────────────

app = Flask(__name__)
ctx = _train_model()


# ── Routes ───────────────────────────────────────────────────


@app.route("/")
def index():
    """Render the main prediction page."""
    return render_template(
        "index.html",
        metrics=ctx["metrics"],
        equation=ctx["equation"],
        coef=ctx["coef"],
        intercept=ctx["intercept"],
        comparison=ctx["comparison"],
        scatter=ctx["scatter"],
    )


@app.route("/predict", methods=["POST"])
def predict():
    """Accept a height (cm) via JSON or form data, return predicted shoe size."""
    try:
        body = request.get_json(silent=True)
        height = float(body["height"]) if body and "height" in body else float(
            request.form.get("height", 0)
        )
    except (ValueError, TypeError):
        return jsonify({"error": "Please provide a valid number for height."}), 400

    if not (HEIGHT_MIN <= height <= HEIGHT_MAX):
        return (
            jsonify({"error": f"Height must be between {HEIGHT_MIN} and {HEIGHT_MAX} cm."}),
            400,
        )

    prediction = float(ctx["model"].predict([[height]])[0][0])

    return jsonify({
        "height": height,
        "predicted_size": round(prediction),
        "predicted_raw": round(prediction, 2),
    })


# ── Entry Point ──────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)
