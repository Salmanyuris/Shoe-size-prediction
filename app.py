"""
Shoe Size Prediction Web Application
Linear Regression model trained on height vs shoe size data.
"""

import os
import json
import numpy as np
import pandas as pd
from io import StringIO
from flask import Flask, render_template, request, jsonify
from sklearn import linear_model
from sklearn.model_selection import train_test_split
import sklearn.metrics as sm

app = Flask(__name__)

# ── Dataset ──────────────────────────────────────────────────
# Height (cm) and Shoe Size pairs from the original dataset.
# Embedded here so the app runs without an external dependency.
DATASET_CSV = """150,36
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


def load_data():
    """Load the embedded dataset into a DataFrame."""
    return pd.read_csv(StringIO(DATASET_CSV), header=None, names=["height", "shoe_size"])


def train_model():
    """Train the linear regression model and return it with metrics."""
    data = load_data()

    x = data["height"].values.reshape(-1, 1)
    y = data["shoe_size"].values.reshape(-1, 1)

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.35, random_state=42
    )

    regressor = linear_model.LinearRegression()
    regressor.fit(x_train, y_train)

    y_pred = regressor.predict(x_test)
    score = regressor.score(x_test, y_test)

    metrics = {
        "mae": round(float(sm.mean_absolute_error(y_test, y_pred)), 4),
        "mse": round(float(sm.mean_squared_error(y_test, y_pred)), 4),
        "median_ae": round(float(sm.median_absolute_error(y_test, y_pred)), 4),
        "r2": round(float(sm.r2_score(y_test, y_pred)), 4),
        "score": round(float(score), 4),
    }

    coef = round(float(regressor.coef_[0][0]), 4)
    intercept = round(float(regressor.intercept_[0]), 4)

    equation = f"Y = {coef}X + {intercept}"

    # Build comparison table from test data
    comparison = []
    for i in range(len(x_test)):
        comparison.append({
            "height": float(x_test[i][0]),
            "actual": float(y_test[i][0]),
            "predicted": round(float(y_pred[i][0])),
        })
    comparison.sort(key=lambda r: r["height"])

    # Scatter data for the chart
    scatter_data = {
        "heights": [float(v) for v in data["height"].values],
        "sizes": [float(v) for v in data["shoe_size"].values],
    }

    return regressor, metrics, equation, coef, intercept, comparison, scatter_data


# Train once at startup
model, model_metrics, model_equation, model_coef, model_intercept, comparison_table, scatter_data = train_model()


@app.route("/")
def index():
    return render_template(
        "index.html",
        metrics=model_metrics,
        equation=model_equation,
        coef=model_coef,
        intercept=model_intercept,
        comparison=comparison_table,
        scatter=scatter_data,
    )


@app.route("/predict", methods=["POST"])
def predict():
    """Accept a height value and return the predicted shoe size."""
    try:
        body = request.get_json(silent=True)
        if body and "height" in body:
            height = float(body["height"])
        else:
            height = float(request.form.get("height", 0))

        if height < 100 or height > 220:
            return jsonify({"error": "Height must be between 100 and 220 cm."}), 400

        prediction = model.predict([[height]])[0][0]
        return jsonify({
            "height": height,
            "predicted_size": round(float(prediction)),
            "predicted_raw": round(float(prediction), 2),
        })
    except (ValueError, TypeError):
        return jsonify({"error": "Please provide a valid number for height."}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)
