import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Severity levels (example, should match model training)
SEVERITY_LEVELS = {
    1: "Low",
    2: "Moderate",
    3: "High",
    4: "Fatal" 
}

# Expected features for the model
# This list should be kept in sync with the training notebook
MODEL_FEATURES = [
    'Temperature(F)',
    'Wind_Chill(F)',
    'Humidity(%)',
    'Pressure(in)',
    'Visibility(mi)',
    'Wind_Speed(mph)',
    'Precipitation(in)',
    'Amenity',
    'Bump',
    'Crossing',
    'Give_Way',
    'Junction',
    'No_Exit',
    'Railway',
    'Roundabout',
    'Station',
    'Stop',
    'Traffic_Calming',
    'Traffic_Signal',
    'Hour',
    'Day_of_Week'
]

def get_logger(name: str):
    """Returns a configured logger instance."""
    return logging.getLogger(name)
