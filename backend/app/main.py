import os
import time
import uvicorn
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.models import AccidentFeatures, PredictionResult, get_logger
from app.inference import TrafficAccidentPredictor

logger = get_logger(__name__)
START_TIME = time.time()

app = FastAPI(
    title="CrashGuard AI - Traffic Accident Severity Prediction API",
    description="High-performance machine learning API for predicting road accident severity and emergency response triage.",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure dynamic CORS for Render, Vercel edge domains, and local development
raw_origins = os.getenv("ALLOWED_ORIGINS", "*")
if raw_origins == "*":
    allow_origins = ["*"]
else:
    allow_origins = [orig.strip() for orig in raw_origins.split(",") if orig.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_origin_regex=r"^https:\/\/.*\.vercel\.app$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize predictor singleton
predictor = TrafficAccidentPredictor()

# Standardized Incident Presets for quick evaluation
INCIDENT_PRESETS = [
    {
        "id": "winter_blizzard",
        "name": "Winter Ice Blizzard",
        "description": "Sub-freezing storm with high winds, slick roads, highway junction, and night conditions.",
        "icon": "❄️",
        "severity_hint": "Critical (Level 4)",
        "data": {
            "Temperature(F)": 22.0,
            "Wind_Chill(F)": 12.0,
            "Humidity(%)": 92.0,
            "Pressure(in)": 29.10,
            "Visibility(mi)": 0.8,
            "Wind_Speed(mph)": 36.0,
            "Precipitation(in)": 0.28,
            "Amenity": False,
            "Bump": False,
            "Crossing": False,
            "Give_Way": False,
            "Junction": True,
            "No_Exit": False,
            "Railway": True,
            "Roundabout": False,
            "Station": False,
            "Stop": False,
            "Traffic_Calming": False,
            "Traffic_Signal": False,
            "Hour": 22,
            "Day_of_Week": 4
        }
    },
    {
        "id": "rush_hour_rain",
        "name": "Rush Hour Intersection",
        "description": "High-volume arterial evening commute under heavy rainfall with multi-directional signals.",
        "icon": "🌧️",
        "severity_hint": "Serious (Level 3)",
        "data": {
            "Temperature(F)": 52.0,
            "Wind_Chill(F)": 50.0,
            "Humidity(%)": 85.0,
            "Pressure(in)": 29.80,
            "Visibility(mi)": 2.5,
            "Wind_Speed(mph)": 16.0,
            "Precipitation(in)": 0.18,
            "Amenity": True,
            "Bump": False,
            "Crossing": True,
            "Give_Way": False,
            "Junction": True,
            "No_Exit": False,
            "Railway": False,
            "Roundabout": False,
            "Station": True,
            "Stop": False,
            "Traffic_Calming": False,
            "Traffic_Signal": True,
            "Hour": 17,
            "Day_of_Week": 3
        }
    },
    {
        "id": "foggy_crossroad",
        "name": "Dense Fog Transit Point",
        "description": "Morning commute in dense valley fog near pedestrian crossing and transit station.",
        "icon": "🌫️",
        "severity_hint": "Moderate (Level 2)",
        "data": {
            "Temperature(F)": 48.0,
            "Wind_Chill(F)": 48.0,
            "Humidity(%)": 95.0,
            "Pressure(in)": 30.05,
            "Visibility(mi)": 0.9,
            "Wind_Speed(mph)": 4.0,
            "Precipitation(in)": 0.0,
            "Amenity": True,
            "Bump": False,
            "Crossing": True,
            "Give_Way": True,
            "Junction": False,
            "No_Exit": False,
            "Railway": False,
            "Roundabout": False,
            "Station": True,
            "Stop": True,
            "Traffic_Calming": True,
            "Traffic_Signal": False,
            "Hour": 7,
            "Day_of_Week": 1
        }
    },
    {
        "id": "sunny_suburban",
        "name": "Clear Suburban Midday",
        "description": "Dry, sunny afternoon on low-speed municipal road with traffic calming features.",
        "icon": "☀️",
        "severity_hint": "Minor (Level 1)",
        "data": {
            "Temperature(F)": 74.0,
            "Wind_Chill(F)": 74.0,
            "Humidity(%)": 45.0,
            "Pressure(in)": 30.12,
            "Visibility(mi)": 10.0,
            "Wind_Speed(mph)": 6.0,
            "Precipitation(in)": 0.0,
            "Amenity": True,
            "Bump": True,
            "Crossing": True,
            "Give_Way": False,
            "Junction": False,
            "No_Exit": False,
            "Railway": False,
            "Roundabout": False,
            "Station": False,
            "Stop": False,
            "Traffic_Calming": True,
            "Traffic_Signal": False,
            "Hour": 13,
            "Day_of_Week": 2
        }
    }
]

@app.get("/")
async def root():
    """Root metadata discovery endpoint."""
    uptime = round(time.time() - START_TIME, 1)
    return {
        "service": "CrashGuard AI - Traffic Accident Severity Prediction API",
        "version": "2.0.0",
        "status": "operational",
        "uptime_seconds": uptime,
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "presets": "/api/presets",
            "documentation": "/docs"
        },
        "model_loaded": predictor.is_model_loaded(),
        "model_source": predictor.model_name
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for Render/container probes and frontend ping."""
    uptime = round(time.time() - START_TIME, 1)
    return {
        "status": "healthy",
        "model_loaded": predictor.is_model_loaded(),
        "model_source": predictor.model_name,
        "uptime_seconds": uptime,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }

@app.get("/api/presets")
async def get_presets():
    """Returns curated incident presets for 1-click evaluation."""
    return {
        "presets": INCIDENT_PRESETS,
        "count": len(INCIDENT_PRESETS)
    }

@app.post("/predict", response_model=PredictionResult)
async def predict_severity(request: AccidentFeatures):
    """Predict traffic accident severity with decomposed risk vector analysis."""
    try:
        # Extract features using Pydantic v2 model_dump with alias support
        features = request.model_dump(by_alias=True)
        logger.info(f"Incoming prediction request: temp={features.get('Temperature(F)')}, vis={features.get('Visibility(mi)')}")
        
        result = predictor.predict(features)
        return result
        
    except ValueError as ve:
        logger.error(f"Input validation error: {ve}")
        raise HTTPException(status_code=400, detail=f"Validation error: {str(ve)}")
    except Exception as e:
        logger.error(f"Unexpected prediction error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
