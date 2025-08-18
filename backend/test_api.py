#!/usr/bin/env python3
"""
Test script for the Traffic Accident Prediction API
"""

import requests
import json

def test_api():
    """Test the prediction API with sample data"""
    url = "http://127.0.0.1:8000/predict"
    
    # Sample test data
    test_data = {
        "temperature": 75.0,
        "wind_chill": 75.0,
        "humidity": 60.0,
        "pressure": 29.92,
        "visibility": 10.0,
        "wind_speed": 10.0,
        "precipitation": 0.0,
        "amenity": False,
        "bump": False,
        "crossing": True,
        "give_way": False,
        "junction": True,
        "no_exit": False,
        "railway": False,
        "roundabout": False,
        "station": False,
        "stop": False,
        "traffic_calming": False,
        "traffic_signal": True,
        "hour": 14,
        "day_of_week": 2
    }
    
    try:
        print("Testing API with sample data...")
        print(f"URL: {url}")
        print(f"Data: {json.dumps(test_data, indent=2)}")
        
        response = requests.post(url, json=test_data)
        
        print(f"\nResponse Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Content: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nPrediction Result:")
            print(f"Severity: {result.get('severity')}")
            print(f"Confidence: {result.get('confidence')}")
            print(f"Explanation: {result.get('explanation')}")
        else:
            print(f"Error: {response.status_code}")
            try:
                error_detail = response.json()
                print(f"Error Detail: {error_detail}")
            except:
                print(f"Raw Error Response: {response.text}")
                
    except Exception as e:
        print(f"Exception occurred: {e}")

def test_health():
    """Test the health endpoint"""
    url = "http://127.0.0.1:8000/health"
    try:
        response = requests.get(url)
        print(f"Health Check - Status: {response.status_code}")
        print(f"Health Response: {response.json()}")
    except Exception as e:
        print(f"Health check failed: {e}")

if __name__ == "__main__":
    print("=== Testing Traffic Accident Prediction API ===")
    test_health()
    print("\n" + "="*50 + "\n")
    test_api()
