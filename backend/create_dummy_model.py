#!/usr/bin/env python3
"""
Create a lightweight dummy model for deployment testing
"""
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from pathlib import Path

# Create a simple dummy model with the same interface
class DummyModel:
    def __init__(self):
        self.feature_names_in_ = np.array([
            'Temperature(F)', 'Wind_Chill(F)', 'Humidity(%)', 'Pressure(in)', 
            'Visibility(mi)', 'Wind_Speed(mph)', 'Precipitation(in)',
            'Amenity', 'Bump', 'Crossing', 'Give_Way', 'Junction', 'No_Exit',
            'Railway', 'Roundabout', 'Station', 'Stop', 'Traffic_Calming',
            'Traffic_Signal', 'Hour', 'Day_of_Week'
        ])
        self.n_features_in_ = 21
        
    def predict(self, X):
        # Return random predictions for demo (0-3 severity levels)
        return np.random.randint(0, 4, size=len(X))
    
    def predict_proba(self, X):
        # Return random probabilities for demo
        n_samples = len(X)
        n_classes = 4
        probs = np.random.random((n_samples, n_classes))
        # Normalize to sum to 1
        probs = probs / probs.sum(axis=1, keepdims=True)
        return probs

def create_dummy_model():
    """Create and save a dummy model for deployment"""
    model = DummyModel()
    
    # Create model directory if it doesn't exist
    model_dir = Path("model")
    model_dir.mkdir(exist_ok=True)
    
    # Save the dummy model
    model_path = model_dir / "model_dummy.pkl"
    joblib.dump(model, model_path)
    print(f"Dummy model saved to {model_path}")
    print(f"Model size: {model_path.stat().st_size / 1024:.2f} KB")

if __name__ == "__main__":
    create_dummy_model()
