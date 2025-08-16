from pydantic import BaseModel, Field
from typing import Optional

class AccidentFeatures(BaseModel):
    """
    Pydantic model for input features for accident severity prediction.
    Fields are based on common features from the US Accidents Dataset.
    """
class AccidentFeatures(BaseModel):
    """
    Pydantic model for input features for accident severity prediction.
    Fields are based on common features from the US Accidents Dataset.
    """
    Temperature_F: float = Field(..., alias="Temperature(F)", example=35.0, description="Temperature in Fahrenheit")
    Wind_Chill_F: Optional[float] = Field(None, alias="Wind_Chill(F)", example=30.0, description="Wind Chill in Fahrenheit")
    Humidity_percent: float = Field(..., alias="Humidity(%)", example=80.0, description="Humidity as a percentage")
    Pressure_in: float = Field(..., alias="Pressure(in)", example=29.5, description="Air pressure in inches")
    Visibility_mi: float = Field(..., alias="Visibility(mi)", example=10.0, description="Visibility in miles")
    Wind_Speed_mph: float = Field(..., alias="Wind_Speed(mph)", example=5.0, description="Wind speed in miles per hour")
    Precipitation_in: Optional[float] = Field(None, alias="Precipitation(in)", example=0.0, description="Precipitation in inches")
    
    # Road conditions
    Amenity: bool = Field(False, example=False, description="Presence of an amenity nearby")
    Bump: bool = Field(False, example=False, description="Presence of a bump or speed hump")
    Crossing: bool = Field(False, example=False, description="Presence of a crossing")
    Give_Way: bool = Field(False, example=False, description="Presence of a give way sign")
    Junction: bool = Field(False, example=False, description="Presence of a junction")
    No_Exit: bool = Field(False, example=False, description="Presence of a no exit sign")
    Railway: bool = Field(False, example=False, description="Presence of a railway crossing")
    Roundabout: bool = Field(False, example=False, description="Presence of a roundabout")
    Station: bool = Field(False, example=False, description="Presence of a station nearby")
    Stop: bool = Field(False, example=False, description="Presence of a stop sign")
    Traffic_Calming: bool = Field(False, example=False, description="Presence of traffic calming measures")
    Traffic_Signal: bool = Field(True, example=True, description="Presence of a traffic signal")
    
    # Time features (to be extracted from timestamp)
    Hour: int = Field(..., example=17, description="Hour of the day (0-23)")
    Day_of_Week: int = Field(..., example=1, description="Day of the week (0=Monday, 6=Sunday)")

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "Temperature(F)": 35.0,
                "Wind_Chill(F)": 30.0,
                "Humidity(%)": 80.0,
                "Pressure(in)": 29.5,
                "Visibility(mi)": 10.0,
                "Wind_Speed(mph)": 5.0,
                "Precipitation(in)": 0.1,
                "Amenity": False,
                "Bump": False,
                "Crossing": True,
                "Give_Way": False,
                "Junction": False,
                "No_Exit": False,
                "Railway": False,
                "Roundabout": False,
                "Station": False,
                "Stop": False,
                "Traffic_Calming": False,
                "Traffic_Signal": True,
                "Hour": 17,
                "Day_of_Week": 2
            }
        }

class PredictionResult(BaseModel):
    """
    Pydantic model for the prediction result.
    """
    severity: str = Field(..., example="Moderate", description="Predicted severity of the accident (e.g., Low, Moderate, High)")
    confidence: float = Field(..., example=0.85, description="Confidence score of the prediction (0.0 to 1.0)")
    explanation: str = Field(..., example="High humidity and the presence of a crossing are contributing factors.", description="A brief explanation of the prediction")
