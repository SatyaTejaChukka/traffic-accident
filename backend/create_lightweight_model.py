#!/usr/bin/env python3
"""
Script to create a lightweight model for deployment
"""
import joblib
import numpy as np
from pathlib import Path

# Simple model that mimics the real model interface
class LightweightModel:
    def __init__(self):
        # Match the real model's expected features
        self.feature_names_in_ = np.array([
            'Temperature(F)', 'Wind_Chill(F)', 'Humidity(%)', 'Pressure(in)', 
            'Visibility(mi)', 'Wind_Speed(mph)', 'Precipitation(in)',
            'Amenity', 'Bump', 'Crossing', 'Give_Way', 'Junction', 'No_Exit',
            'Railway', 'Roundabout', 'Station', 'Stop', 'Traffic_Calming',
            'Traffic_Signal', 'Hour', 'Day_of_Week'
        ])
        self.n_features_in_ = 21
        
        # Simple rule-based logic for demo purposes
        self.weights = np.array([
            0.1, 0.1, 0.05, 0.02, -0.2, 0.15, 0.3,  # Weather features
            0.1, 0.2, 0.3, 0.1, 0.4, 0.1,           # Road features part 1
            0.2, 0.3, 0.1, 0.2, 0.1, 0.4,           # Road features part 2
            0.2, 0.1                                  # Time features
        ])
        
    def predict(self, X):
        """Predict severity based on simple rules"""
        if len(X.shape) == 1:
            X = X.reshape(1, -1)
            
        predictions = []
        for row in X:
            # Simple scoring based on weighted features
            score = np.dot(row, self.weights)
            
            # Convert score to severity levels (0-3)
            if score < -0.5:
                severity = 0  # Low
            elif score < 0:
                severity = 1  # Medium
            elif score < 0.5:
                severity = 2  # High
            else:
                severity = 3  # Severe
                
            predictions.append(severity)
            
        return np.array(predictions)
    
    def predict_proba(self, X):
        """Return probability distributions"""
        if len(X.shape) == 1:
            X = X.reshape(1, -1)
            
        predictions = self.predict(X)
        probabilities = []
        
        for pred in predictions:
            # Create probability distribution based on prediction
            probs = np.array([0.1, 0.1, 0.1, 0.1])  # Base probabilities
            probs[pred] = 0.7  # High confidence for predicted class
            probabilities.append(probs)
            
        return np.array(probabilities)

def create_lightweight_model():
    """Create and save a lightweight model"""
    model = LightweightModel()
    
    # Ensure model directory exists
    model_dir = Path("model")
    model_dir.mkdir(exist_ok=True)
    
    # Save the model
    model_path = model_dir / "model.pkl"
    joblib.dump(model, model_path)
    
    print(f"Lightweight model created at: {model_path}")
    print(f"Model size: {model_path.stat().st_size / 1024:.2f} KB")
    
    # Test the model
    test_data = np.random.random((1, 21))
    prediction = model.predict(test_data)
    probabilities = model.predict_proba(test_data)
    
    print(f"Test prediction: {prediction[0]}")
    print(f"Test probabilities: {probabilities[0]}")

if __name__ == "__main__":
    create_lightweight_model()
