import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Ensure backend directory is in sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.main import app

client = TestClient(app)

def test_root_endpoint():
    """Verify root discovery endpoint returns service metadata."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "operational"
    assert "version" in data
    assert "endpoints" in data
    assert data["model_loaded"] is True

def test_health_endpoint():
    """Verify health check returns healthy status and loaded model info."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True
    assert "RandomForestClassifier" in data["model_source"]
    assert "uptime_seconds" in data

def test_presets_endpoint():
    """Verify preset scenarios are correctly structured."""
    response = client.get("/api/presets")
    assert response.status_code == 200
    data = response.json()
    assert "presets" in data
    assert data["count"] >= 4
    preset = data["presets"][0]
    assert "id" in preset
    assert "data" in preset
    assert "Temperature(F)" in preset["data"]

def test_predict_minor_scenario():
    """Verify low-risk sunny suburban condition yields Minor (Level 1) or Moderate."""
    payload = {
        "Temperature(F)": 75.0,
        "Wind_Chill(F)": 75.0,
        "Humidity(%)": 40.0,
        "Pressure(in)": 30.15,
        "Visibility(mi)": 10.0,
        "Wind_Speed(mph)": 5.0,
        "Precipitation(in)": 0.0,
        "Amenity": True,
        "Bump": True,
        "Crossing": False,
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
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert result["severity_level"] in [1, 2]
    assert result["confidence"] > 0.4
    assert "risk_breakdown" in result
    assert result["risk_breakdown"]["composite_hazard_index"] < 40.0
    assert len(result["recommendations"]) > 0

def test_predict_critical_blizzard_scenario():
    """Verify freezing blizzard junction yields Critical (Level 4) or Serious."""
    payload = {
        "Temperature(F)": 18.0,
        "Wind_Chill(F)": 5.0,
        "Humidity(%)": 95.0,
        "Pressure(in)": 28.90,
        "Visibility(mi)": 0.5,
        "Wind_Speed(mph)": 42.0,
        "Precipitation(in)": 0.35,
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
        "Hour": 23,
        "Day_of_Week": 5
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert result["severity_level"] in [3, 4]
    assert result["risk_breakdown"]["weather_hazard"] >= 70.0
    assert any("precipitation" in f.lower() or "visibility" in f.lower() or "freezing" in f.lower() for f in result["contributing_factors"])

def test_predict_validation_error():
    """Verify Pydantic validation rejects invalid range values."""
    invalid_payload = {
        "Temperature(F)": 75.0,
        "Humidity(%)": 150.0,  # Invalid: ge=0, le=100
        "Hour": 25             # Invalid: ge=0, le=23
    }
    response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422  # FastAPI validation error

def test_cors_headers():
    """Verify CORS preflight or response headers are present for Vercel apps."""
    headers = {
        "Origin": "https://my-accident-app.vercel.app",
        "Access-Control-Request-Method": "POST"
    }
    response = client.options("/predict", headers=headers)
    assert response.status_code in [200, 204]
    assert response.headers.get("access-control-allow-origin") == "https://my-accident-app.vercel.app"
