from pathlib import Path
from datetime import datetime, timedelta

import joblib
import json
import numpy as np

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# --------------------------------------------------
# 1. LOAD SAVED MODELS AND CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = PROJECT_ROOT / "models"

xgb_model = joblib.load(MODEL_DIR / "xgboost_model.pkl")
calibration_model = joblib.load(MODEL_DIR / "calibration_model.pkl")

with open(MODEL_DIR / "model_config.json", "r") as file:
    config = json.load(file)

INTERVAL_WIDTH = config["interval_width_mw"]


# --------------------------------------------------
# 2. CREATE FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Smart Energy Prediction System",
    description="Electricity demand forecasting and reliability assessment API",
    version="1.0.0"
)


# --------------------------------------------------
# 3. DEFINE INPUT FORMAT
# --------------------------------------------------

class PredictionRequest(BaseModel):
    last_timestamp: datetime = Field(
        description="Timestamp of the latest hourly demand observation"
    )

    demand_history: list[float] = Field(
        description="The latest 169 consecutive hourly demand observations",
        min_length=169,
        max_length=169
    )


# --------------------------------------------------
# 4. HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Smart Energy Prediction System API is running!",
        "status": "active"
    }


# --------------------------------------------------
# 5. NEXT-HOUR PREDICTION ENDPOINT
# --------------------------------------------------

@app.post("/predict")
def predict_demand(request: PredictionRequest):

    history = np.array(request.demand_history, dtype=float)

    if not np.all(np.isfinite(history)) or np.any(history <= 0):
        raise HTTPException(
            status_code=400,
            detail="Demand history must contain 169 positive, finite values."
        )

    last_timestamp = request.last_timestamp

    prediction_timestamp = last_timestamp + timedelta(hours=1)

    # Build features using the same definitions as model training
    features = {
        "hour": prediction_timestamp.hour,
        "day_of_week": prediction_timestamp.weekday(),
        "month": prediction_timestamp.month,
        "is_weekend": int(prediction_timestamp.weekday() >= 5),
        "current_demand": history[-1],
        "lag_1": history[-2],
        "lag_24": history[-25],
        "lag_168": history[-169]
    }

    feature_order = config["features"]

    input_data = np.array(
        [[features[column] for column in feature_order]]
    )

    # Primary next-hour prediction
    prediction = float(xgb_model.predict(input_data)[0])

    # Separate calibrated prediction for uncertainty interval
    calibrated_prediction = float(
        calibration_model.predict(input_data)[0]
    )

    lower_bound = calibrated_prediction - INTERVAL_WIDTH
    upper_bound = calibrated_prediction + INTERVAL_WIDTH

    return {
        "country": config["primary_country"],
        "prediction_timestamp": prediction_timestamp.isoformat(),
        "predicted_demand_mw": round(prediction, 2),
        "uncertainty_interval": {
            "lower_bound_mw": round(lower_bound, 2),
            "upper_bound_mw": round(upper_bound, 2),
            "nominal_level": "90%"
        },
        "model": config["best_model"],
        "prediction_horizon": "Next 1 hour"
    }