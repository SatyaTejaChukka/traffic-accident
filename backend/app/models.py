from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import logging
from datetime import datetime

# Severity levels mapping
SEVERITY_LEVELS = {
    0: "Low",
    1: "Medium", 
    2: "High",
    3: "Severe"
}

# Model features - corrected to match actual model training data
MODEL_FEATURES = [
    'Temperature(F)', 'Wind_Chill(F)', 'Humidity(%)', 'Pressure(in)', 
    'Visibility(mi)', 'Wind_Speed(mph)', 'Precipitation(in)',
    'Amenity', 'Bump', 'Crossing', 'Give_Way', 'Junction', 'No_Exit',
    'Railway', 'Roundabout', 'Station', 'Stop', 'Traffic_Calming',
    'Traffic_Signal', 'Hour', 'Day_of_Week'
]

def get_logger(name: str) -> logging.Logger:
    """Get configured logger instance"""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

class AccidentFeatures(BaseModel):
    """Input features for accident severity prediction"""
    temperature: float = Field(..., alias="Temperature(F)", description="Temperature in Fahrenheit")
    wind_chill: float = Field(..., alias="Wind_Chill(F)", description="Wind chill in Fahrenheit")  
    humidity: float = Field(..., alias="Humidity(%)", description="Humidity percentage")
    pressure: float = Field(..., alias="Pressure(in)", description="Pressure in inches")
    visibility: float = Field(..., alias="Visibility(mi)", description="Visibility in miles")
    wind_speed: float = Field(..., alias="Wind_Speed(mph)", description="Wind speed in mph")
    precipitation: float = Field(..., alias="Precipitation(in)", description="Precipitation in inches")
    amenity: bool = Field(..., description="Presence of amenity")
    bump: bool = Field(..., description="Presence of bump")
    crossing: bool = Field(..., description="Presence of crossing")
    give_way: bool = Field(..., description="Presence of give way")
    junction: bool = Field(..., description="Presence of junction")
    no_exit: bool = Field(..., description="Presence of no exit")
    railway: bool = Field(..., description="Presence of railway")
    roundabout: bool = Field(..., description="Presence of roundabout")
    station: bool = Field(..., description="Presence of station")
    stop: bool = Field(..., description="Presence of stop")
    traffic_calming: bool = Field(..., description="Presence of traffic calming")
    traffic_signal: bool = Field(..., description="Presence of traffic signal")
    hour: int = Field(..., description="Hour of the day (0-23)")
    day_of_week: int = Field(..., description="Day of the week (0-6)")

    class Config:
        populate_by_name = True

class PredictionResult(BaseModel):
    """Prediction result from the model"""
    severity: str = Field(..., description="Predicted accident severity level")
    confidence: float = Field(..., description="Prediction confidence score")
    explanation: str = Field(..., description="Explanation for the prediction")
