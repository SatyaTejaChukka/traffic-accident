#!/usr/bin/env python3
"""
Quick utility script to generate or regenerate the deployment model.
Calls backend/create_lightweight_model.py to produce an authentic scikit-learn model.
"""
from create_lightweight_model import train_and_save_model

if __name__ == "__main__":
    train_and_save_model()
