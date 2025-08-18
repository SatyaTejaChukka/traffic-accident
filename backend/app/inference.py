import joblib
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, Any

from app.models import AccidentFeatures, PredictionResult, SEVERITY_LEVELS, MODEL_FEATURES, get_logger

logger = get_logger(__name__)

class TrafficAccidentPredictor:
    """Traffic accident severity prediction model wrapper"""
    def __init__(self):
        self.model = None
        self.feature_columns = MODEL_FEATURES
        self.load_model()

    def load_model(self):
        """Load the trained model"""
        try:
            MODEL_DIR = Path(__file__).parent.parent / "model"
            MODEL_PATH = MODEL_DIR / "model.pkl"
            DUMMY_MODEL_PATH = MODEL_DIR / "model_dummy.pkl"
            
            if MODEL_PATH.exists():
                self.model = joblib.load(MODEL_PATH)
                logger.info("Model loaded successfully from local file")
            elif DUMMY_MODEL_PATH.exists():
                self.model = joblib.load(DUMMY_MODEL_PATH)
                logger.info("Dummy model loaded for deployment testing")
            else:
                # Try to download from S3 or URL (placeholder for now)
                logger.warning(f"No model file found at {MODEL_PATH} or {DUMMY_MODEL_PATH}")
                logger.info("Model not available - predictions will return default response")
                self.model = None
                
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None

    def is_model_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.model is not None

    def preprocess_data(self, data: Dict[str, Any]) -> pd.DataFrame:
        """Preprocess input data for prediction"""
        try:
            # Create a proper mapping from input to model features
            processed_data = {
                'Temperature(F)': float(data.get('Temperature(F)', data.get('temperature', 0))),
                'Wind_Chill(F)': float(data.get('Wind_Chill(F)', data.get('wind_chill', data.get('Temperature(F)', data.get('temperature', 0))))),
                'Humidity(%)': float(data.get('Humidity(%)', data.get('humidity', 0))),
                'Pressure(in)': float(data.get('Pressure(in)', data.get('pressure', 29.92))),
                'Visibility(mi)': float(data.get('Visibility(mi)', data.get('visibility', 10))),
                'Wind_Speed(mph)': float(data.get('Wind_Speed(mph)', data.get('wind_speed', 0))),
                'Precipitation(in)': float(data.get('Precipitation(in)', data.get('precipitation', 0))),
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
                'Day_of_Week': int(data.get('Day_of_Week', data.get('day_of_week', 0)))
            }
            
            # Ensure all required features are present and in correct order
            df = pd.DataFrame([processed_data])
            df = df.reindex(columns=self.feature_columns, fill_value=0)
            
            return df
            
        except Exception as e:
            logger.error(f"Error in data preprocessing: {e}")
            raise ValueError(f"Data preprocessing failed: {e}")

    def generate_explanation(self, features: Dict[str, Any]) -> str:
        """Generate a simple explanation for the prediction"""
        factors = []
        if features.get('Precipitation(in)', 0) > 0.1:
            factors.append("significant precipitation")
        if features.get('Visibility(mi)', 10) < 2:
            factors.append("low visibility")
        if features.get('Wind_Speed(mph)', 0) > 30:
            factors.append("high wind speed")
        if features.get('Traffic_Signal', False):
            factors.append("presence of a traffic signal")
        if features.get('Junction', False):
            factors.append("at a junction")
        return "Key contributing factors include: " + ", ".join(factors) if factors else "Prediction based on overall conditions."

    def predict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Make prediction"""
        if not self.is_model_loaded():
            return {
                "severity": "Unavailable",
                "confidence": 0.0,
                "explanation": "Model is not loaded. Please train the model by running the notebook."
            }
        try:
            logger.info(f"Processing prediction request with data: {data}")
            processed_data = self.preprocess_data(data)
            logger.info(f"Processed data shape: {processed_data.shape}")
            logger.info(f"Processed data columns: {list(processed_data.columns)}")
            
            prediction = self.model.predict(processed_data)[0]
            probabilities = self.model.predict_proba(processed_data)
            confidence = probabilities[0][prediction] if len(probabilities[0]) > prediction else 0.5
            
            severity_label = SEVERITY_LEVELS.get(int(prediction), "Unknown")
            explanation = self.generate_explanation(data)
            
            result = {
                "severity": severity_label,
                "confidence": round(float(confidence), 4),
                "explanation": explanation
            }
            logger.info(f"Prediction result: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Prediction failed: {e}", exc_info=True)
            return {
                "severity": "Error",
                "confidence": 0.0,
                "explanation": f"An error occurred during prediction: {str(e)}"
            }
