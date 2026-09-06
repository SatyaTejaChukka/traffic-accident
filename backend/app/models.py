from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any, List
import logging
from datetime import datetime

# Severity definitions aligned with US Accidents Dataset (Sobhan Moosavi)
SEVERITY_LEVELS: Dict[int, Dict[str, Any]] = {
    1: {
        "name": "Minor",
        "badge": "Level 1 - Minor Impact",
        "color": "#10B981",
        "description": "Minimal traffic delay, localized impact, rapid clearance expected."
    },
    2: {
        "name": "Moderate",
        "badge": "Level 2 - Moderate Disruption",
        "color": "#F59E0B",
        "description": "Partial lane obstruction, moderate traffic queue, standard emergency response."
    },
    3: {
        "name": "Serious",
        "badge": "Level 3 - Serious Incident",
        "color": "#F97316",
        "description": "Major traffic blockage, potential vehicle incapacitation and injuries, extended delay."
    },
    4: {
        "name": "Critical",
        "badge": "Level 4 - Critical Emergency",
        "color": "#EF4444",
        "description": "Severe multi-vehicle collision or major roadway closure, immediate priority EMS dispatch."
    }
}

# Legacy 0-3 mapping fallback for backwards compatibility
LEGACY_SEVERITY_MAP: Dict[int, int] = {
    0: 1,
    1: 2,
    2: 3,
    3: 4
}

# 21 Canonical features expected by the scikit-learn model
MODEL_FEATURES: List[str] = [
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
    """Input features for accident severity prediction with dual alias support."""
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    temperature: float = Field(70.0, alias="Temperature(F)", description="Temperature in Fahrenheit")
    wind_chill: Optional[float] = Field(None, alias="Wind_Chill(F)", description="Wind chill in Fahrenheit")
    humidity: float = Field(50.0, alias="Humidity(%)", ge=0.0, le=100.0, description="Humidity percentage")
    pressure: float = Field(29.92, alias="Pressure(in)", description="Atmospheric pressure in inches")
    visibility: float = Field(10.0, alias="Visibility(mi)", ge=0.0, description="Visibility in miles")
    wind_speed: float = Field(5.0, alias="Wind_Speed(mph)", ge=0.0, description="Wind speed in mph")
    precipitation: float = Field(0.0, alias="Precipitation(in)", ge=0.0, description="Precipitation in inches")
    
    amenity: bool = Field(False, alias="Amenity", description="Presence of nearby amenity")
    bump: bool = Field(False, alias="Bump", description="Presence of speed bump")
    crossing: bool = Field(False, alias="Crossing", description="Presence of pedestrian crossing")
    give_way: bool = Field(False, alias="Give_Way", description="Presence of give-way sign")
    junction: bool = Field(False, alias="Junction", description="Presence of highway/street junction")
    no_exit: bool = Field(False, alias="No_Exit", description="Presence of dead end / no exit")
    railway: bool = Field(False, alias="Railway", description="Presence of railroad crossing")
    roundabout: bool = Field(False, alias="Roundabout", description="Presence of traffic circle/roundabout")
    station: bool = Field(False, alias="Station", description="Presence of bus or transit station")
    stop: bool = Field(False, alias="Stop", description="Presence of stop sign")
    traffic_calming: bool = Field(False, alias="Traffic_Calming", description="Presence of traffic calming features")
    traffic_signal: bool = Field(False, alias="Traffic_Signal", description="Presence of traffic light/signal")
    
    hour: int = Field(12, alias="Hour", ge=0, le=23, description="Hour of the day (0-23)")
    day_of_week: int = Field(2, alias="Day_of_Week", ge=0, le=6, description="Day of the week (0=Monday, 6=Sunday)")

class RiskBreakdown(BaseModel):
    """Categorical risk scores computed from environmental features."""
    weather_hazard: float = Field(..., description="Weather vulnerability index (0-100)")
    infrastructure_hazard: float = Field(..., description="Roadway infrastructure risk score (0-100)")
    temporal_hazard: float = Field(..., description="Time of day / congestion factor (0-100)")
    composite_hazard_index: float = Field(..., description="Overall combined hazard index (0-100)")

class PredictionResult(BaseModel):
    """Comprehensive prediction response payload"""
    model_config = ConfigDict(protected_namespaces=())

    severity: str = Field(..., description="Predicted accident severity category (Minor, Moderate, Serious, Critical)")
    severity_level: int = Field(..., description="Numeric severity class (1 to 4)")
    badge: str = Field(..., description="Formatted badge label")
    color: str = Field(..., description="Semantic color hex for UI rendering")
    confidence: float = Field(..., description="Prediction confidence score (0.0 to 1.0)")
    confidence_percent: float = Field(..., description="Prediction confidence as percentage (0.0 to 100.0)")
    class_probabilities: Dict[str, float] = Field(..., description="Probability distribution across all 4 severity classes")
    explanation: str = Field(..., description="Human-readable summary of the prediction")
    contributing_factors: List[str] = Field(default_factory=list, description="List of primary environmental and roadway risk drivers")
    risk_breakdown: RiskBreakdown = Field(..., description="Decomposed risk vector scores")
    recommendations: List[str] = Field(default_factory=list, description="Actionable safety and emergency dispatch recommendations")
    model_source: str = Field("RandomForestClassifier", description="Source of the prediction engine")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
