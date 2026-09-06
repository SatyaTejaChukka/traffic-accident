# CrashGuard AI — Traffic Incident Severity & Emergency Dispatch Intelligence

[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?style=flat&logo=python)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3+-F7931E.svg?style=flat&logo=scikit-learn)](https://scikit-learn.org/)
[![Vercel](https://img.shields.io/badge/Frontend-Vercel-000000.svg?style=flat&logo=vercel)](https://vercel.com)
[![Render](https://img.shields.io/badge/Backend-Render-46E3B7.svg?style=flat&logo=render)](https://render.com)
[![Tests](https://img.shields.io/badge/Tests-7%2F7%20Passed-brightgreen.svg?style=flat)](./backend/tests/test_api.py)

**CrashGuard AI** is a production-grade machine learning platform for assessing road traffic accident severity, calculating multi-vector hazard scores, and generating actionable emergency dispatch recommendations in real-time.

Configured for **Zero-Downtime Deployment**:
- **Frontend Dashboard**: Globally distributed on **Vercel** (Edge CDN)
- **Backend API**: Scalable web service on **Render** (FastAPI + Python 3.11)

---

## 🌟 Key Features

- **Accurate 4-Level Severity Classification**:
  - **Level 1 (Minor)**: Localized impact, rapid roadside clearance.
  - **Level 2 (Moderate)**: Single lane obstruction, standby EMS, moderate delay.
  - **Level 3 (Serious)**: Multi-lane blockage, potential vehicle incapacitation and injuries.
  - **Level 4 (Critical)**: Major highway collision/closure, immediate priority multi-unit EMS dispatch.
- **Cyber-Slate Modern Dashboard**: Glassmorphism cards, glowing semantic severity tokens, responsive on all devices.
- **Dynamic Environmental Controls**: Dual-synchronized sliders and numeric inputs for meteorological conditions (temperature, wind chill, visibility, precipitation, crosswind velocity, barometric pressure, humidity).
- **Interactive Roadway Hazard Markers**: 12 POI toggles (highway junctions, railroad crossings, traffic signals, calming features, transit stations).
- **Real-Time Client-Side Hazard Index**: Pre-computes composite hazard scores on the fly.
- **Animated Radial Confidence Gauge**: Displays model certainty and probability distributions.
- **Multi-Vector Risk Decomposition**: Deconstructs risk into Weather Vulnerability, Infrastructure Hazard, and Temporal Congestion factors.
- **1-Click Evaluation Presets**: Pre-configured real-world scenarios (Winter Ice Blizzard, Rush Hour Intersection, Dense Fog Crossing, Sunny Suburban Midday).
- **API Connection Manager & Cold-Start Intelligence**: In-app modal with latency ping test, dynamic URL switching, and Render free-tier cold-start alerts.
- **One-Click Incident Export**: Copy formatted incident briefings to clipboard or generate printable reports.

---

## 🏗️ System Architecture

```
                               ┌─────────────────────────┐
                               │       Web Client        │
                               │   (Desktop / Mobile)    │
                               └────────────┬────────────┘
                                            │
                     ┌──────────────────────┴──────────────────────┐
                     │                                             │
                     ▼                                             ▼
          ┌─────────────────────┐                       ┌─────────────────────┐
          │     Vercel Edge     │                       │     Render API      │
          │  Frontend SPA / CDN │ ───── REST JSON ────▶ │  FastAPI + ML Model │
          │  (HTML5, CSS3, JS)  │                       │    (Python 3.11)    │
          └─────────────────────┘                       └─────────────────────┘
```

---

## 🚀 Quick Start (Local Development)

### 1. Prerequisites
- Python 3.11+
- Git

### 2. Run Automated Test Suite
```bash
pytest backend/tests/test_api.py -v
```

### 3. Start Backend Server
```bash
python backend/start_server.py
# Backend API is active at http://127.0.0.1:8000
# Interactive Swagger Documentation: http://127.0.0.1:8000/docs
```

### 4. Start Frontend Application
```bash
cd frontend
python -m http.server 8080
# Open http://localhost:8080 in your browser
```

---

## ☁️ Deployment Instructions

For complete step-by-step production deployment instructions to **Render** and **Vercel**, please refer to:

👉 **[DEPLOYMENT.md](./DEPLOYMENT.md)**

### Render (Backend)
- Deploy using the root [render.yaml](./render.yaml) Blueprint:
  - Runtime: `Python 3.11`
  - Build Command: `pip install -r backend/requirements.txt`
  - Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - Health Check: `/health`

### Vercel (Frontend)
- Deploy using the root [vercel.json](./vercel.json) or [frontend/vercel.json](./frontend/vercel.json):
  - Framework: `Other`
  - Zero build configuration needed.

---

## 📡 API Reference

### `GET /health`
Returns service status, loaded model type, and system uptime.
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_source": "RandomForestClassifier (model.pkl)",
  "uptime_seconds": 182.4
}
```

### `GET /api/presets`
Returns curated incident scenarios for instant evaluation.

### `POST /predict`
Evaluates environmental and roadway conditions to predict accident severity.

**Sample Request Body:**
```json
{
  "Temperature(F)": 22.0,
  "Wind_Chill(F)": 12.0,
  "Humidity(%)": 92.0,
  "Pressure(in)": 29.10,
  "Visibility(mi)": 0.8,
  "Wind_Speed(mph)": 36.0,
  "Precipitation(in)": 0.28,
  "Junction": true,
  "Railway": true,
  "Traffic_Signal": false,
  "Hour": 22,
  "Day_of_Week": 4
}
```

**Sample Response Body:**
```json
{
  "severity": "Critical",
  "severity_level": 4,
  "badge": "Level 4 - Critical Emergency",
  "color": "#EF4444",
  "confidence": 0.927,
  "confidence_percent": 92.7,
  "explanation": "Incident assessed as Critical Severity (Level 4 - Critical Emergency) with 92.7% model certainty. Severe multi-vehicle collision or major roadway closure, immediate priority EMS dispatch.",
  "contributing_factors": [
    "Heavy precipitation (0.28 in)",
    "Dense fog / severe low visibility (0.8 mi)",
    "Freezing temperature hazard (22.0°F, black ice potential)",
    "High-velocity crosswinds (36.0 mph)",
    "High-speed highway/arterial junction merge point",
    "Active railroad grade crossing hazard",
    "Late-night reduced ambient visibility & driver fatigue window (22:00 hrs)"
  ],
  "risk_breakdown": {
    "weather_hazard": 100.0,
    "infrastructure_hazard": 95.0,
    "temporal_hazard": 55.0,
    "composite_hazard_index": 89.2
  },
  "recommendations": [
    "CRITICAL EMERGENCY PROTOCOL: Immediate multi-agency priority dispatch (EMS, Rescue, State Patrol).",
    "Full roadway corridor shutdown recommended with active detour routing.",
    "Deploy incident command post and life-safety medical evacuation if required.",
    "Notify regional emergency management and media alert systems immediately."
  ]
}
```

---

## 📄 License
MIT License
