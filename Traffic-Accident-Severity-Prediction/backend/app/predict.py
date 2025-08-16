import joblib
import pandas as pd
from pathlib import Path
from app.schemas import AccidentFeatures
from app.utils import get_logger, MODEL_FEATURES, SEVERITY_LEVELS

logger = get_logger(__name__)

# --- Model Loading ---
MODEL_DIR = Path(__file__).parent.parent / "model"
MODEL_PATH = MODEL_DIR / "model.pkl"

model = None

try:
    logger.info(f"Attempting to load model from: {MODEL_PATH}")
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        logger.info("Model loaded successfully.")
    else:
        model = None
        logger.warning(f"Model file not found at {MODEL_PATH}. The predict endpoint will return placeholder data.")
        logger.warning("Please run the EDA_and_Modeling.ipynb notebook to generate the model file.")
except Exception as e:
    logger.error(f"Error loading model: {e}")
    model = None

def preprocess(features: AccidentFeatures) -> pd.DataFrame:
    """
    Preprocesses the input features into a DataFrame that the model can use.
    Ensures the feature order and types are correct.
    """
    # Convert Pydantic model to a dictionary using aliases
    data = features.dict(by_alias=True)

    # Handle potential missing optional fields by providing a default (e.g., 0 or mean)
    # This should align with the notebook's preprocessing for missing values.
    data['Wind_Chill(F)'] = data.get('Wind_Chill(F)', data['Temperature(F)'])
    data['Precipitation(in)'] = data.get('Precipitation(in)', 0.0)

    # Create a DataFrame
    df = pd.DataFrame([data])

    # Create a DataFrame
    df = pd.DataFrame([data])

    # Ensure all required columns are present and in the correct order
    df = df.reindex(columns=MODEL_FEATURES)

    # Convert boolean flags to integers (0 or 1) as the model likely expects
    for col in df.select_dtypes(include='bool').columns:
        df[col] = df[col].astype(int)

    logger.info(f"Preprocessed DataFrame columns: {df.columns.tolist()}")
    logger.info(f"Preprocessed DataFrame sample:\n{df.head()}")
    
    return df

def predict_severity(features: AccidentFeatures) -> dict:
    """
    Predicts accident severity based on input features.
    
    If no model is loaded, returns a placeholder response.
    """
    if model is None:
        logger.warning("No model loaded. Returning placeholder prediction.")
        return {
            "severity": "Unavailable",
            "confidence": 0.0,
            "explanation": "Model is not loaded. Please train the model by running the notebook."
        }

    try:
        # Preprocess the input data
        processed_df = preprocess(features)

        # Make prediction and get probabilities
        prediction = model.predict(processed_df)[0]
        probabilities = model.predict_proba(processed_df)[0]

        # Get the confidence for the predicted class
        confidence = probabilities[prediction]
        
        # Map prediction index to severity level
        severity_label = SEVERITY_LEVELS.get(prediction, "Unknown")

        # Create a simple explanation
        explanation = generate_explanation(features)

        logger.info(f"Prediction successful: {severity_label} with {confidence:.2f} confidence.")

        return {
            "severity": severity_label,
            "confidence": round(confidence, 4),
            "explanation": explanation
        }
    except Exception as e:
        logger.error(f"Prediction failed: {e}", exc_info=True)
        # In case of a failure, return a structured error response
        return {
            "severity": "Error",
            "confidence": 0.0,
            "explanation": f"An error occurred during prediction: {e}"
        }

def generate_explanation(features: AccidentFeatures) -> str:
    """
    Generates a simple, rule-based explanation for the prediction.
    This can be enhanced with more sophisticated methods like SHAP if needed.
    """
    factors = []
    if features.Precipitation_in and features.Precipitation_in > 0.1:
        factors.append("significant precipitation")
    if features.Visibility_mi < 2:
        factors.append("low visibility")
    if features.Wind_Speed_mph > 30:
        factors.append("high wind speed")
    if features.Traffic_Signal:
        factors.append("presence of a traffic signal")
    if features.Junction:
        factors.append("at a junction")

    if not factors:
        return "Prediction based on overall conditions."
    
    return f"Key contributing factors include: {', '.join(factors)}."
