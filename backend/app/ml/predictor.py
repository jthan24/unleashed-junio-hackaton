"""
Public interface for the ML prediction feature.
Loads a saved model for the given item, triggering training if none exists.
"""
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.ml.trainer import predict_from_saved, train_model


async def predict_consumption(session: AsyncSession, item_id: UUID) -> dict:
    """
    Returns consumption prediction for the next 30 days.
    Trains the model on-demand if no saved model exists.
    """
    result = predict_from_saved(item_id)

    if result is None:
        # No model saved yet — train now and retry
        await train_model(session, item_id)
        result = predict_from_saved(item_id)

    if result is None:
        # Still None means no SALIDA history at all
        return {
            "item_id": str(item_id),
            "predicted_units_next_30d": 0,
            "confidence": "low",
            "weeks_of_data": 0,
            "method": "none",
            "message": "No withdrawal history available for this item.",
        }

    return {"item_id": str(item_id), **result}
