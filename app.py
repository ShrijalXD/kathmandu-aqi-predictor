import os
import joblib
import numpy as np
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


MODEL_PATH = "aqi_model.pkl"
model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None


@app.route("/")
def home():
    return render_template("index.html")


# ---> ADDED ROUTE TO SOLVE THE FAVICON ERROR <---
@app.route("/favicon.ico")
def favicon():
    """Handles the browser's automatic favicon request with a 204 No Content status."""
    return "", 204


@app.route("/predict", methods=["POST"])
def predict():
    if model is None:
        return (
            jsonify({"error": "Model file not found. Run train_model.py first."}),
            500,
        )

    try:
        data = request.get_json()
        temp = float(data["temperature"])
        humidity = float(data["humidity"])
        wind_speed = float(data["wind_speed"])
        soil_moisture = float(data["soil_moisture"])
        month = int(data["month"])
        hour = int(data["hour"])

        features = np.array(
            [[temp, humidity, wind_speed, soil_moisture, month, hour]]
        )
        prediction = float(model.predict(features)[0])

        # Health status & category determination
        if prediction <= 50:
            category, color, advice = (
                "Good",
                "#2ecc71",
                "Air quality is satisfactory. Enjoy outdoor activities!",
            )
        elif prediction <= 100:
            category, color, advice = (
                "Moderate",
                "#f1c40f",
                "Air quality is acceptable.",
            )
        elif prediction <= 150:
            category, color, advice = (
                "Unhealthy for Sensitive Groups",
                "#e67e22",
                "Sensitive groups should reduce outdoor exercise.",
            )
        elif prediction <= 200:
            category, color, advice = (
                "Unhealthy",
                "#e74c3c",
                "Everyone should limit outdoor activity.",
            )
        else:
            category, color, advice = (
                "Very Unhealthy",
                "#8e44ad",
                "Health warning: Avoid all physical activity outside.",
            )

        return jsonify(
            {
                "aqi": round(prediction, 1),
                "category": category,
                "color": color,
                "advice": advice,
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5001)
