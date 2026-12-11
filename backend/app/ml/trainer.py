"""
Trains a LinearRegression model per item based on weekly SALIDA movement history.
Falls back to a rolling 4-week average if fewer than 4 data points exist.
Models are serialized to /app/ml/models/<item_id>.pkl using joblib.
"""
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import MovementType
from app.models.movement import Movement

MODELS_DIR = Path(__file__).parent / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

MIN_WEEKS_FOR_MODEL = 4


def _model_path(item_id: UUID) -> Path:
    return MODELS_DIR / f"{item_id}.pkl"


async def train_model(session: AsyncSession, item_id: UUID) -> dict:
    """
    Fetches SALIDA movements for the item, aggregates by ISO week,
    trains a LinearRegression, and saves it. Returns metadata.
    """
    result = await session.execute(
        select(Movement.occurred_at, Movement.quantity)
        .where(Movement.item_id == item_id)
        .where(Movement.type == MovementType.SALIDA)
        .order_by(Movement.occurred_at)
    )
    rows = result.all()

    if not rows:
        return {"item_id": str(item_id), "weeks": 0, "method": "none"}

    df = pd.DataFrame(rows, columns=["occurred_at", "quantity"])
    df["occurred_at"] = pd.to_datetime(df["occurred_at"], utc=True)
    df["week"] = df["occurred_at"].dt.isocalendar().week.astype(int)
    df["year"] = df["occurred_at"].dt.isocalendar().year.astype(int)
    df["year_week"] = df["year"] * 100 + df["week"]

    weekly = df.groupby("year_week")["quantity"].sum().reset_index()
    weekly = weekly.sort_values("year_week").reset_index(drop=True)
    weekly["week_index"] = range(len(weekly))

    n_weeks = len(weekly)

    if n_weeks < MIN_WEEKS_FOR_MODEL:
        # Store rolling average as fallback
        avg = float(weekly["quantity"].mean())
        model_data = {"method": "average", "value": avg, "weeks": n_weeks}
    else:
        X = weekly["week_index"].values.reshape(-1, 1)
        y = weekly["quantity"].values
        model = LinearRegression()
        model.fit(X, y)
        model_data = {
            "method": "linear_regression",
            "model": model,
            "last_week_index": int(weekly["week_index"].max()),
            "weeks": n_weeks,
        }

    joblib.dump(model_data, _model_path(item_id))
    return {"item_id": str(item_id), "weeks": n_weeks, "method": model_data["method"]}


def predict_from_saved(item_id: UUID) -> dict | None:
    """
    Loads the saved model and predicts consumption for the next 30 days (~4.3 weeks).
    Returns None if no model exists.
    """
    path = _model_path(item_id)
    if not path.exists():
        return None

    model_data = joblib.load(path)
    weeks = model_data.get("weeks", 0)

    if model_data["method"] == "average":
        predicted = round(model_data["value"] * 4.3)
    elif model_data["method"] == "linear_regression":
        model: LinearRegression = model_data["model"]
        next_week = model_data["last_week_index"] + 1
        # Predict for the next ~4 weeks and sum
        future_weeks = np.array(range(next_week, next_week + 5)).reshape(-1, 1)
        predicted = max(0, round(float(model.predict(future_weeks).sum())))
    else:
        return None

    if weeks >= 8:
        confidence = "high"
    elif weeks >= 4:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "predicted_units_next_30d": predicted,
        "confidence": confidence,
        "weeks_of_data": weeks,
        "method": model_data["method"],
    }
