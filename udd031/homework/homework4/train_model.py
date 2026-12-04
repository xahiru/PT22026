"""Train the crowding model used by the CrowdCast demo.

The dataset is synthetic but built from a transparent formula (peak-hour
Gaussians, weather and calendar effects) so the demo behaves like a real
forecasting service without shipping a large dataset to the Space.

Run:  python train_model.py
Out:  model.pkl
"""

import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import HistGradientBoostingRegressor

RNG = np.random.default_rng(7)

ROUTES = ["R1 · Central Loop", "R2 · Riverside", "R3 · Airport Express", "R4 · University Line"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEATHER = ["Clear", "Cloudy", "Rain", "Heavy rain"]

ROUTE_BASE = {"R1 · Central Loop": 18, "R2 · Riverside": 10,
              "R3 · Airport Express": 6, "R4 · University Line": 14}
WEATHER_ADD = {"Clear": 0, "Cloudy": 3, "Rain": 9, "Heavy rain": 15}


def _peak(hour, mu, sigma, height):
    return height * np.exp(-0.5 * ((hour - mu) / sigma) ** 2)


def crowding(route, hour, weekday, weather, holiday, temperature):
    base = ROUTE_BASE[route]
    morning = _peak(hour, 8.2, 1.5, 42)
    evening = _peak(hour, 18.1, 1.8, 38)
    midday = _peak(hour, 13.0, 2.4, 12)

    day = WEEKDAYS.index(weekday)
    weekly = -12 if day >= 5 else 0
    friday = 4 if day == 4 else 0
    holiday_effect = -18 if holiday else 0
    weather_effect = WEATHER_ADD[weather]
    temp_effect = 0.35 * max(0, temperature - 28)

    value = base + morning + evening + midday + weekly + friday
    value += holiday_effect + weather_effect + temp_effect + RNG.normal(0, 3.2)
    return float(np.clip(value, 2, 99))


def build(n=6000):
    rows = []
    for _ in range(n):
        route = ROUTES[RNG.integers(len(ROUTES))]
        weekday = WEEKDAYS[RNG.integers(len(WEEKDAYS))]
        weather = WEATHER[RNG.integers(len(WEATHER))]
        hour = float(RNG.integers(5, 24))
        holiday = int(RNG.random() < 0.08)
        temperature = float(RNG.normal(27, 4))
        rows.append({
            "route_id": ROUTES.index(route),
            "hour": hour,
            "weekday": WEEKDAYS.index(weekday),
            "weather_id": WEATHER.index(weather),
            "holiday": holiday,
            "temperature": temperature,
            "label": crowding(route, hour, weekday, weather, holiday, temperature),
        })
    return pd.DataFrame(rows)


def main():
    df = build()
    features = ["route_id", "hour", "weekday", "weather_id", "holiday", "temperature"]
    model = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.07, max_depth=6, random_state=7)
    model.fit(df[features], df["label"])

    residual = df["label"] - model.predict(df[features])
    print(f"MAE: {np.abs(residual).mean():.2f} points")

    joblib.dump({"model": model, "features": features}, "model.pkl")
    print("saved model.pkl")


if __name__ == "__main__":
    main()