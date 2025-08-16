from fastapi import APIRouter, HTTPException
from app.schemas import AccidentFeatures, PredictionResult
from app.predict import predict_severity
from app.utils import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.post("/predict", response_model=PredictionResult)
def handle_prediction(features: AccidentFeatures):
    """
    Accepts accident features and returns a severity prediction.

    - **features**: An `AccidentFeatures` object containing the data for prediction.
    - **returns**: A `PredictionResult` object with the prediction details.
    """
    logger.info(f"Received prediction request with features: {features.dict()})")
    try:
        prediction = predict_severity(features)
        if prediction["severity"] == "Error":
            raise HTTPException(status_code=500, detail=prediction["explanation"])
        return prediction
    except Exception as e:
        logger.error(f"Error during prediction endpoint handling: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An internal server error occurred.")

@router.get("/health", response_model=dict[str, str])
def health_check():
    """
    Simple health check endpoint to confirm the API is running.
    """
    logger.info("Health check endpoint was called.")
    return {"status": "ok"}
