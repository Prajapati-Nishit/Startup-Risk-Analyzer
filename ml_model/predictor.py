"""
Startup Risk Predictor utility for loading and using the trained model.
"""

import joblib
import numpy as np
import pandas as pd
from datetime import datetime
import os


class StartupRiskPredictor:
    """
    Utility class for loading and using the trained startup risk prediction model.
    """
    
    def __init__(self, model_path='ml_model/startup_risk_model.pkl'):
        self.model_path = model_path
        self.model_data = None
        self.is_loaded = False
        
    def load_model(self):
        """
        Load the trained model and preprocessors.
        """
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found: {self.model_path}")
            
            self.model_data = joblib.load(self.model_path)
            self.is_loaded = True
            
            print(f"Model loaded successfully!")
            print(f"Model version: {self.model_data.get('model_version', 'Unknown')}")
            print(f"Trained at: {self.model_data.get('trained_at', 'Unknown')}")
            
            return True
            
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            return False
    
    def preprocess_input(self, startup_data):
        """
        Preprocess input data for prediction.
        
        Args:
            startup_data (dict): Dictionary containing startup features
            
        Returns:
            np.array: Preprocessed feature array
        """
        if not self.is_loaded:
            if not self.load_model():
                raise RuntimeError("Model not loaded")
        
        # Create DataFrame from input
        df = pd.DataFrame([startup_data])
        
        # Encode categorical variables
        label_encoders = self.model_data['label_encoders']
        
        for col, encoder in label_encoders.items():
            if col in df.columns:
                try:
                    df[col] = encoder.transform(df[col])
                except ValueError:
                    # Handle unseen categories
                    df[col] = 0  # Default to first category
        
        # Feature engineering (same as training)
        df['funding_per_employee'] = df['funding_amount'] / df['team_size']
        df['revenue_to_burn_ratio'] = df['monthly_revenue'] / (df['burn_rate'] + 1)
        df['customer_per_employee'] = df['customer_count'] / df['team_size']
        df['market_penetration'] = df['monthly_revenue'] * 12 / (df['market_size'] * 1000000 + 1)
        
        # Handle infinite values
        df = df.replace([np.inf, -np.inf], 0)
        df = df.fillna(0)
        
        # Ensure all required features are present
        feature_names = self.model_data['feature_names']
        for feature in feature_names:
            if feature not in df.columns:
                df[feature] = 0
        
        # Select and order features
        X = df[feature_names].values
        
        # Scale features (if using Linear Regression)
        model = self.model_data['model']
        if hasattr(model, 'coef_'):  # Linear model
            scaler = self.model_data['scaler']
            X = scaler.transform(X)
        
        return X
    
    def predict_risk(self, startup_data):
        """
        Predict startup risk.
        
        Args:
            startup_data (dict): Dictionary containing startup features
            
        Returns:
            dict: Prediction results
        """
        try:
            # Preprocess input
            X = self.preprocess_input(startup_data)
            
            # Make prediction
            model = self.model_data['model']
            risk_score = model.predict(X)[0]
            
            # Ensure risk is between 0 and 1
            risk_score = np.clip(risk_score, 0, 1)
            
            # Calculate success probability
            success_probability = 1 - risk_score
            
            # Categorize risk
            if risk_score <= 0.25:
                risk_level = 'low'
                risk_description = 'Low Risk - Strong potential for success'
            elif risk_score <= 0.5:
                risk_level = 'medium'
                risk_description = 'Medium Risk - Moderate potential with some concerns'
            elif risk_score <= 0.75:
                risk_level = 'high'
                risk_description = 'High Risk - Significant challenges ahead'
            else:
                risk_level = 'very_high'
                risk_description = 'Very High Risk - Major concerns for viability'
            
            # Get feature importance (if available)
            feature_importance = None
            if hasattr(model, 'feature_importances_'):
                feature_names = self.model_data['feature_names']
                importance_dict = dict(zip(feature_names, model.feature_importances_))
                # Sort by importance
                feature_importance = dict(sorted(importance_dict.items(), 
                                               key=lambda x: x[1], reverse=True)[:5])
            
            return {
                'risk_score': float(risk_score),
                'success_probability': float(success_probability),
                'risk_level': risk_level,
                'risk_description': risk_description,
                'risk_percentage': round(risk_score * 100, 1),
                'success_percentage': round(success_probability * 100, 1),
                'feature_importance': feature_importance,
                'model_version': self.model_data.get('model_version', 'Unknown'),
                'prediction_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'error': f"Prediction failed: {str(e)}",
                'risk_score': None,
                'success_probability': None
            }
    
    def get_model_info(self):
        """
        Get information about the loaded model.
        """
        if not self.is_loaded:
            return None
        
        return {
            'model_version': self.model_data.get('model_version', 'Unknown'),
            'trained_at': self.model_data.get('trained_at', 'Unknown'),
            'feature_count': len(self.model_data.get('feature_names', [])),
            'features': self.model_data.get('feature_names', [])
        }


# Global predictor instance
_predictor_instance = None

def get_predictor():
    """
    Get or create a global predictor instance.
    """
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = StartupRiskPredictor()
    return _predictor_instance
