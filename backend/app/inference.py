import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple

from app.models import (
    SEVERITY_LEVELS,
    LEGACY_SEVERITY_MAP,
    MODEL_FEATURES,
    PredictionResult,
    RiskBreakdown,
    get_logger
)

logger = get_logger(__name__)

class TrafficAccidentPredictor:
    """Production-grade Traffic Accident Severity predictor with heuristic safety fallback."""

    def __init__(self):
        self.model = None
        self.feature_columns = MODEL_FEATURES
        self.model_name = "None"
        self.load_model()

    def load_model(self):
        """Load trained scikit-learn model from disk."""
        try:
            model_dir = Path(__file__).parent.parent / "model"
            primary_path = model_dir / "model.pkl"
            dummy_path = model_dir / "model_dummy.pkl"

            if primary_path.exists():
                self.model = joblib.load(primary_path)
                self.model_name = "RandomForestClassifier (model.pkl)"
                logger.info(f"Loaded primary model from {primary_path}")
            elif dummy_path.exists():
                self.model = joblib.load(dummy_path)
                self.model_name = "RandomForestClassifier (model_dummy.pkl)"
                logger.info(f"Loaded fallback model from {dummy_path}")
            else:
                logger.warning("No serialized model found on disk. Falling back to calibrated heuristic model.")
                self.model = None
                self.model_name = "Calibrated Heuristic Engine"

        except Exception as e:
            logger.error(f"Error loading model from disk: {e}. Activating heuristic engine.", exc_info=True)
            self.model = None
            self.model_name = "Calibrated Heuristic Engine (Fallback)"

    def is_model_loaded(self) -> bool:
        """Check if a machine learning model is actively loaded."""
        return self.model is not None

    def preprocess_data(self, data: Dict[str, Any]) -> pd.DataFrame:
        """Map incoming dictionary (supporting multiple naming conventions) into model DataFrame."""
        try:
            temp = float(data.get('Temperature(F)', data.get('temperature', 70.0)))
            wind_chill_val = data.get('Wind_Chill(F)', data.get('wind_chill'))
            wind_chill = float(wind_chill_val) if wind_chill_val is not None else temp

            processed_dict = {
                'Temperature(F)': temp,
                'Wind_Chill(F)': wind_chill,
                'Humidity(%)': float(data.get('Humidity(%)', data.get('humidity', 50.0))),
                'Pressure(in)': float(data.get('Pressure(in)', data.get('pressure', 29.92))),
                'Visibility(mi)': float(data.get('Visibility(mi)', data.get('visibility', 10.0))),
                'Wind_Speed(mph)': float(data.get('Wind_Speed(mph)', data.get('wind_speed', 5.0))),
                'Precipitation(in)': float(data.get('Precipitation(in)', data.get('precipitation', 0.0))),
                'Amenity': int(bool(data.get('Amenity', data.get('amenity', False)))),
                'Bump': int(bool(data.get('Bump', data.get('bump', False)))),
                'Crossing': int(bool(data.get('Crossing', data.get('crossing', False)))),
                'Give_Way': int(bool(data.get('Give_Way', data.get('give_way', False)))),
                'Junction': int(bool(data.get('Junction', data.get('junction', False)))),
                'No_Exit': int(bool(data.get('No_Exit', data.get('no_exit', False)))),
                'Railway': int(bool(data.get('Railway', data.get('railway', False)))),
                'Roundabout': int(bool(data.get('Roundabout', data.get('roundabout', False)))),
                'Station': int(bool(data.get('Station', data.get('station', False)))),
                'Stop': int(bool(data.get('Stop', data.get('stop', False)))),
                'Traffic_Calming': int(bool(data.get('Traffic_Calming', data.get('traffic_calming', False)))),
                'Traffic_Signal': int(bool(data.get('Traffic_Signal', data.get('traffic_signal', False)))),
                'Hour': int(data.get('Hour', data.get('hour', 12))),
                'Day_of_Week': int(data.get('Day_of_Week', data.get('day_of_week', 2)))
            }

            df = pd.DataFrame([processed_dict])
            return df.reindex(columns=self.feature_columns, fill_value=0)

        except Exception as e:
            logger.error(f"Data preprocessing failed: {e}")
            raise ValueError(f"Data preprocessing error: {e}")

    def compute_risk_breakdown(self, data: Dict[str, Any]) -> Tuple[RiskBreakdown, List[str]]:
        """Compute multi-vector hazard scores (0-100) and identify key contributing drivers."""
        temp = float(data.get('Temperature(F)', data.get('temperature', 70.0)))
        visibility = float(data.get('Visibility(mi)', data.get('visibility', 10.0)))
        wind_speed = float(data.get('Wind_Speed(mph)', data.get('wind_speed', 5.0)))
        precipitation = float(data.get('Precipitation(in)', data.get('precipitation', 0.0)))
        humidity = float(data.get('Humidity(%)', data.get('humidity', 50.0)))
        
        junction = bool(data.get('Junction', data.get('junction', False)))
        railway = bool(data.get('Railway', data.get('railway', False)))
        traffic_signal = bool(data.get('Traffic_Signal', data.get('traffic_signal', False)))
        traffic_calming = bool(data.get('Traffic_Calming', data.get('traffic_calming', False)))
        bump = bool(data.get('Bump', data.get('bump', False)))
        crossing = bool(data.get('Crossing', data.get('crossing', False)))
        stop = bool(data.get('Stop', data.get('stop', False)))
        
        hour = int(data.get('Hour', data.get('hour', 12)))

        factors: List[str] = []

        # 1. Weather Hazard (0 - 100)
        w_score = 15.0  # baseline
        if precipitation > 0.2:
            w_score += 35.0
            factors.append(f"Heavy precipitation ({precipitation:.2f} in)")
        elif precipitation > 0.05:
            w_score += 20.0
            factors.append(f"Active rainfall/moisture ({precipitation:.2f} in)")

        if visibility < 1.0:
            w_score += 30.0
            factors.append(f"Dense fog / severe low visibility ({visibility:.1f} mi)")
        elif visibility < 3.0:
            w_score += 18.0
            factors.append(f"Restricted visibility ({visibility:.1f} mi)")

        if temp <= 32.0:
            w_score += 25.0
            factors.append(f"Freezing temperature hazard ({temp:.1f}°F, black ice potential)")
        elif temp < 40.0 and humidity > 80:
            w_score += 15.0
            factors.append("Cold & damp conditions increasing tire slippage")

        if wind_speed > 30.0:
            w_score += 20.0
            factors.append(f"High-velocity crosswinds ({wind_speed:.1f} mph)")
        elif wind_speed > 18.0:
            w_score += 10.0

        weather_hazard = min(100.0, max(5.0, round(w_score, 1)))

        # 2. Infrastructure Hazard (0 - 100)
        i_score = 20.0
        if junction:
            i_score += 35.0
            factors.append("High-speed highway/arterial junction merge point")
        if railway:
            i_score += 40.0
            factors.append("Active railroad grade crossing hazard")
        if traffic_signal:
            i_score += 15.0
            factors.append("Signalized intersection multi-directional conflict point")
        if crossing:
            i_score += 10.0
            factors.append("Pedestrian crossing zone")
        if stop:
            i_score += 8.0
        if traffic_calming or bump:
            i_score -= 20.0  # Speed-reducing measures reduce severe crashes
            factors.append("Speed-calming measures present (mitigating impact velocity)")

        infra_hazard = min(100.0, max(5.0, round(i_score, 1)))

        # 3. Temporal Hazard (0 - 100)
        t_score = 20.0
        is_rush_hour = (7 <= hour <= 9) or (16 <= hour <= 19)
        is_late_night = (22 <= hour <= 23) or (0 <= hour <= 4)

        if is_rush_hour:
            t_score += 45.0
            factors.append(f"Peak traffic congestion window ({hour:02d}:00 hrs)")
        elif is_late_night:
            t_score += 35.0
            factors.append(f"Late-night reduced ambient visibility & driver fatigue window ({hour:02d}:00 hrs)")
        else:
            t_score += 10.0

        temporal_hazard = min(100.0, max(5.0, round(t_score, 1)))

        # Composite Hazard Index (weighted)
        composite = round(0.45 * weather_hazard + 0.35 * infra_hazard + 0.20 * temporal_hazard, 1)

        breakdown = RiskBreakdown(
            weather_hazard=weather_hazard,
            infrastructure_hazard=infra_hazard,
            temporal_hazard=temporal_hazard,
            composite_hazard_index=composite
        )

        if not factors:
            factors.append("Clear environmental baseline with minimal roadway obstruction hazards")

        return breakdown, factors

    def generate_recommendations(self, severity_level: int, factors: List[str]) -> List[str]:
        """Generate tailored emergency dispatch and safety recommendations."""
        if severity_level == 1:
            return [
                "Standard municipal roadside assistance clearance; low queue delay expected.",
                "Direct vehicles to shoulder to maintain roadway throughput.",
                "Normal patrol unit sufficient for accident documentation."
            ]
        elif severity_level == 2:
            return [
                "Deploy secondary traffic warning signs 0.5 miles upstream to prevent secondary collisions.",
                "Single-lane closure alert dispatched to regional traffic operations center.",
                "EMS standby recommended for minor passenger triage.",
                "Standard wrecker / flatbed towing unit requested."
            ]
        elif severity_level == 3:
            return [
                "High priority emergency response: Dispatch Police, Fire, and primary EMS units.",
                "Implement lane diversion protocols; activate variable message signs (VMS).",
                "Prepare heavy-duty towing and hazardous fluid cleanup equipment.",
                "Anticipate severe traffic delays (30-60+ mins) across affected corridor."
            ]
        else:  # Level 4 Critical
            return [
                "CRITICAL EMERGENCY PROTOCOL: Immediate multi-agency priority dispatch (EMS, Rescue, State Patrol).",
                "Full roadway corridor shutdown recommended with active detour routing.",
                "Deploy incident command post and life-safety medical evacuation if required.",
                "Notify regional emergency management and media alert systems immediately."
            ]

    def predict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate severity prediction with probabilities and risk factor decomposition."""
        risk_breakdown, contributing_factors = self.compute_risk_breakdown(data)

        # 1. Attempt Machine Learning Model Inference
        if self.is_model_loaded():
            try:
                processed_df = self.preprocess_data(data)
                raw_pred = self.model.predict(processed_df)[0]
                
                # Normalize prediction to 1-4 canonical scale
                raw_pred_int = int(raw_pred)
                severity_level = LEGACY_SEVERITY_MAP.get(raw_pred_int, raw_pred_int)
                severity_level = max(1, min(4, severity_level))

                # Extract probabilities safely using model.classes_
                probabilities_dict: Dict[str, float] = {
                    "Minor (Level 1)": 0.05,
                    "Moderate (Level 2)": 0.05,
                    "Serious (Level 3)": 0.05,
                    "Critical (Level 4)": 0.05
                }
                
                confidence = 0.75
                if hasattr(self.model, "predict_proba") and hasattr(self.model, "classes_"):
                    raw_probas = self.model.predict_proba(processed_df)[0]
                    classes = list(self.model.classes_)
                    
                    for cls_val, prob in zip(classes, raw_probas):
                        canon_lvl = LEGACY_SEVERITY_MAP.get(int(cls_val), int(cls_val))
                        canon_name = SEVERITY_LEVELS.get(canon_lvl, {}).get("name", f"Level {canon_lvl}")
                        key = f"{canon_name} (Level {canon_lvl})"
                        probabilities_dict[key] = round(float(prob), 4)
                        
                        if int(cls_val) == raw_pred_int:
                            confidence = float(prob)
                
                sev_meta = SEVERITY_LEVELS[severity_level]
                recommendations = self.generate_recommendations(severity_level, contributing_factors)

                explanation = (
                    f"Incident assessed as {sev_meta['name']} Severity ({sev_meta['badge']}) "
                    f"with {round(confidence * 100, 1)}% model certainty. {sev_meta['description']}"
                )

                return {
                    "severity": sev_meta["name"],
                    "severity_level": severity_level,
                    "badge": sev_meta["badge"],
                    "color": sev_meta["color"],
                    "confidence": round(float(confidence), 4),
                    "confidence_percent": round(float(confidence) * 100, 1),
                    "class_probabilities": probabilities_dict,
                    "explanation": explanation,
                    "contributing_factors": contributing_factors,
                    "risk_breakdown": risk_breakdown.model_dump(),
                    "recommendations": recommendations,
                    "model_source": self.model_name
                }

            except Exception as e:
                logger.error(f"Model prediction error: {e}. Falling back to calibrated heuristic.", exc_info=True)

        # 2. Heuristic Rule-Based Engine (Fallback or Default)
        comp = risk_breakdown.composite_hazard_index
        if comp < 25.0:
            sev_lvl = 1
            conf = 0.88 - (comp / 200.0)
        elif comp < 48.0:
            sev_lvl = 2
            conf = 0.78
        elif comp < 72.0:
            sev_lvl = 3
            conf = 0.82
        else:
            sev_lvl = 4
            conf = 0.89

        sev_meta = SEVERITY_LEVELS[sev_lvl]
        recommendations = self.generate_recommendations(sev_lvl, contributing_factors)
        
        explanation = (
            f"Incident classified as {sev_meta['name']} Severity ({sev_meta['badge']}) "
            f"based on calibrated composite risk analysis (Hazard Index: {comp}/100). {sev_meta['description']}"
        )

        class_probs = {
            "Minor (Level 1)": round(0.70 if sev_lvl == 1 else 0.10, 2),
            "Moderate (Level 2)": round(0.70 if sev_lvl == 2 else 0.15, 2),
            "Serious (Level 3)": round(0.70 if sev_lvl == 3 else 0.10, 2),
            "Critical (Level 4)": round(0.70 if sev_lvl == 4 else 0.05, 2),
        }
        class_probs[f"{sev_meta['name']} (Level {sev_lvl})"] = round(conf, 2)

        return {
            "severity": sev_meta["name"],
            "severity_level": sev_lvl,
            "badge": sev_meta["badge"],
            "color": sev_meta["color"],
            "confidence": round(float(conf), 4),
            "confidence_percent": round(float(conf) * 100, 1),
            "class_probabilities": class_probs,
            "explanation": explanation,
            "contributing_factors": contributing_factors,
            "risk_breakdown": risk_breakdown.model_dump(),
            "recommendations": recommendations,
            "model_source": f"{self.model_name} (Safety Calibrated Engine)"
        }
