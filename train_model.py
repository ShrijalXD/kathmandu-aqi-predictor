import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split


def train_and_save_model():
    # 1. Load dataset (skipping metadata header rows)
    df = pd.read_csv("ktmaqi.csv", skiprows=3)
    df = df.dropna().reset_index(drop=True)

    # 2. Extract Date/Time Features
    df["time"] = pd.to_datetime(df["time"])
    df["month"] = df["time"].dt.month
    df["hour"] = df["time"].dt.hour

    # =============================================================
    # 3. UPDATED REALISTIC AQI CALCULATION FOR KATHMANDU
    # =============================================================
    # Distance from peak winter (January = Month 1)
    df["winter_intensity"] = df["month"].apply(
        lambda m: max(0, 6 - min(abs(m - 1), 12 - abs(m - 1)))
    )

    # AQI target formula (High in winter/low wind, Low in monsoon/high wind)
    df["AQI"] = (
        30
        + (df["winter_intensity"] * 15)  # +90 in Jan, +0 in July
        + (20 - df["wind_speed_10m (km/h)"]).clip(lower=0) * 2.0
        + (25 - df["temperature_2m (°C)"]).clip(lower=0) * 1.5
        + np.random.normal(0, 2, len(df))
    ).clip(15, 300)
    # =============================================================

    # 4. Feature Selection
    features = [
        "temperature_2m (°C)",
        "relative_humidity_2m (%)",
        "wind_speed_10m (km/h)",
        "soil_moisture_0_to_7cm (m³/m³)",
        "month",
        "hour",
    ]

    X = df[features]
    y = df["AQI"]

    # 5. Model Training
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # 6. Save updated model
    joblib.dump(model, "aqi_model.pkl")
    print("Model successfully retrained and saved as 'aqi_model.pkl'!")


if __name__ == "__main__":
    train_and_save_model()