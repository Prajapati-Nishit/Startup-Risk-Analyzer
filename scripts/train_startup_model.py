"""
Script to train the startup risk prediction model.
Run this script to generate training data and train the model.
"""

import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml_model.train_model import main

if __name__ == "__main__":
    print("Training Startup Risk Prediction Model...")
    print("This will generate synthetic data and train the ML model.")
    print("Please wait, this may take a few minutes...")
    print("-" * 50)
    
    main()
    
    print("-" * 50)
    print("Training complete! You can now use the model in your Django app.")
    print("To test the model, run: python -c \"from ml_model.predictor import get_predictor; p = get_predictor(); print(p.get_model_info())\"")
