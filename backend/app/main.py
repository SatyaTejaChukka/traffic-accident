from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from typing import Dict, Any

from app.models import AccidentFeatures, PredictionResult, get_logger
from app.inference import TrafficAccidentPredictor

logger = get_logger(__name__)

app = FastAPI(
    title="Traffic Accident Severity Prediction API",
    description="API for predicting traffic accident severity based on various features.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

predictor = TrafficAccidentPredictor()

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Traffic Accident Severity Prediction API is running"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "model_loaded": predictor.is_model_loaded()}

@app.post("/predict", response_model=PredictionResult)
async def predict_severity(request: AccidentFeatures):
    """Predict accident severity based on features"""
    try:
        logger.info(f"Received prediction request: {request}")
        features = request.dict(by_alias=True)
        logger.info(f"Converted features: {features}")
        
        prediction = predictor.predict(features)
        logger.info(f"Prediction result: {prediction}")
        
        if prediction["severity"] == "Error":
            logger.error(f"Prediction error: {prediction['explanation']}")
            raise HTTPException(status_code=500, detail=prediction["explanation"])
            
        return prediction
    except ValueError as ve:
        logger.error(f"Validation error: {str(ve)}")
        raise HTTPException(status_code=400, detail=f"Validation error: {str(ve)}")
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
