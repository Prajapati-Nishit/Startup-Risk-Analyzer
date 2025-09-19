"""
Machine Learning model training script for startup risk prediction.
This script generates synthetic training data, trains a linear regression model,
and saves it for use in the Django application.
"""

import matplotlib
matplotlib.use("Agg")  # Use non-GUI backend for servers/Windows without Tcl/Tk

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.ensemble import RandomForestRegressor
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set random seed for reproducibility
np.random.seed(42)

class StartupRiskPredictor:
    """
    Startup Risk Prediction Model Class
    """
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        self.model_version = "v1.0"
        
    def generate_synthetic_data(self, n_samples=5000):
        """
        Generate synthetic startup data for training.
        """
        print(f"Generating {n_samples} synthetic startup records...")
        
        # Industry distribution (realistic weights)
        industries = ['technology', 'healthcare', 'finance', 'education', 'retail', 
                     'manufacturing', 'real_estate', 'food_beverage', 'transportation', 
                     'entertainment', 'energy', 'other']
        industry_weights = [0.25, 0.15, 0.12, 0.08, 0.10, 0.08, 0.05, 0.07, 0.04, 0.03, 0.02, 0.01]
        
        # Product stage distribution
        stages = ['idea', 'prototype', 'mvp', 'launched', 'scaling']
        stage_weights = [0.15, 0.25, 0.30, 0.25, 0.05]
        
        data = []
        
        for i in range(n_samples):
            # Basic features
            industry = np.random.choice(industries, p=industry_weights)
            product_stage = np.random.choice(stages, p=stage_weights)
            
            # Generate correlated features based on industry and stage
            if industry == 'technology':
                base_funding = np.random.lognormal(13, 1.5)  # Higher funding for tech
                base_market_size = np.random.lognormal(4, 1)
            elif industry == 'healthcare':
                base_funding = np.random.lognormal(12.5, 1.2)
                base_market_size = np.random.lognormal(3.5, 0.8)
            else:
                base_funding = np.random.lognormal(11, 1)
                base_market_size = np.random.lognormal(3, 0.7)
            
            # Stage-based adjustments
            stage_multipliers = {'idea': 0.1, 'prototype': 0.3, 'mvp': 0.6, 'launched': 1.0, 'scaling': 1.5}
            funding_amount = base_funding * stage_multipliers[product_stage]
            
            # Team size (correlated with funding and stage)
            if funding_amount > 1000000:
                team_size = np.random.randint(10, 50)
            elif funding_amount > 100000:
                team_size = np.random.randint(3, 15)
            else:
                team_size = np.random.randint(1, 5)
            
            # Market size
            market_size = base_market_size
            
            # Founder experience (affects success probability)
            founder_experience = np.random.randint(0, 25)
            
            # Additional metrics
            if product_stage in ['launched', 'scaling']:
                monthly_revenue = np.random.lognormal(8, 2) if np.random.random() > 0.3 else 0
                customer_count = int(np.random.lognormal(5, 2)) if monthly_revenue > 0 else 0
            else:
                monthly_revenue = 0
                customer_count = 0
            
            burn_rate = funding_amount * 0.1 * np.random.uniform(0.5, 2.0) / 12  # Monthly burn
            
            # Calculate risk based on realistic business logic
            risk_factors = []
            
            # Funding adequacy (runway)
            runway_months = funding_amount / max(burn_rate, 1000) if burn_rate > 0 else 24
            if runway_months < 6:
                risk_factors.append(0.4)
            elif runway_months < 12:
                risk_factors.append(0.2)
            else:
                risk_factors.append(0.0)
            
            # Team size risk
            if team_size < 2:
                risk_factors.append(0.3)
            elif team_size > 30:
                risk_factors.append(0.2)
            else:
                risk_factors.append(0.0)
            
            # Experience factor
            if founder_experience < 2:
                risk_factors.append(0.3)
            elif founder_experience > 10:
                risk_factors.append(-0.2)
            else:
                risk_factors.append(0.0)
            
            # Product stage risk
            stage_risk = {'idea': 0.4, 'prototype': 0.3, 'mvp': 0.2, 'launched': 0.1, 'scaling': 0.0}
            risk_factors.append(stage_risk[product_stage])
            
            # Revenue traction
            if product_stage in ['launched', 'scaling'] and monthly_revenue == 0:
                risk_factors.append(0.3)
            elif monthly_revenue > burn_rate:
                risk_factors.append(-0.3)
            else:
                risk_factors.append(0.0)
            
            # Market size factor
            if market_size < 10:  # Small market
                risk_factors.append(0.2)
            elif market_size > 1000:  # Large market
                risk_factors.append(-0.1)
            else:
                risk_factors.append(0.0)
            
            # Calculate final risk (0-1 scale)
            base_risk = 0.5  # Baseline 50% risk
            risk_adjustment = sum(risk_factors)
            predicted_risk = np.clip(base_risk + risk_adjustment + np.random.normal(0, 0.1), 0, 1)
            
            data.append({
                'funding_amount': funding_amount,
                'team_size': team_size,
                'industry_type': industry,
                'market_size': market_size,
                'founder_experience': founder_experience,
                'product_stage': product_stage,
                'monthly_revenue': monthly_revenue,
                'customer_count': customer_count,
                'burn_rate': burn_rate,
                'predicted_risk': predicted_risk
            })
        
        df = pd.DataFrame(data)
        print(f"Generated dataset shape: {df.shape}")
        print(f"Risk distribution - Mean: {df['predicted_risk'].mean():.3f}, Std: {df['predicted_risk'].std():.3f}")
        
        return df
    
    def preprocess_data(self, df):
        """
        Preprocess the data for training.
        """
        print("Preprocessing data...")
        
        # Create feature matrix
        features = df.copy()
        target = features.pop('predicted_risk')
        
        # Encode categorical variables
        categorical_columns = ['industry_type', 'product_stage']
        
        for col in categorical_columns:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
                features[col] = self.label_encoders[col].fit_transform(features[col])
            else:
                features[col] = self.label_encoders[col].transform(features[col])
        
        # Feature engineering
        features['funding_per_employee'] = features['funding_amount'] / features['team_size']
        features['revenue_to_burn_ratio'] = features['monthly_revenue'] / (features['burn_rate'] + 1)
        features['customer_per_employee'] = features['customer_count'] / features['team_size']
        features['market_penetration'] = features['monthly_revenue'] * 12 / (features['market_size'] * 1000000 + 1)
        
        # Handle infinite values
        features = features.replace([np.inf, -np.inf], 0)
        features = features.fillna(0)
        
        self.feature_names = features.columns.tolist()
        
        return features, target
    
    def train_model(self, X, y):
        """
        Train the machine learning model.
        """
        print("Training machine learning model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train multiple models and select the best
        models = {
            'Linear Regression': LinearRegression(),
            'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42)
        }
        
        best_model = None
        best_score = -np.inf
        best_name = ""
        
        for name, model in models.items():
            if name == 'Linear Regression':
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
            
            r2 = r2_score(y_test, y_pred)
            mse = mean_squared_error(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)
            
            print(f"\n{name} Performance:")
            print(f"  R² Score: {r2:.4f}")
            print(f"  MSE: {mse:.4f}")
            print(f"  MAE: {mae:.4f}")
            
            if r2 > best_score:
                best_score = r2
                best_model = model
                best_name = name
        
        print(f"\nBest model: {best_name} (R² = {best_score:.4f})")
        self.model = best_model
        
        # Store test data for evaluation
        if best_name == 'Linear Regression':
            self.X_test = X_test_scaled
        else:
            self.X_test = X_test
        self.y_test = y_test
        
        return best_score
    
    def save_model(self, filepath='ml_model/startup_risk_model.pkl'):
        """
        Save the trained model and preprocessors.
        """
        print(f"Saving model to {filepath}...")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names,
            'model_version': self.model_version,
            'trained_at': datetime.now().isoformat()
        }
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        joblib.dump(model_data, filepath)
        print("Model saved successfully!")
    
    def create_visualizations(self):
        """
        Create and save model performance visualizations.
        """
        print("Creating visualizations...")
        
        # Predictions vs Actual
        y_pred = self.model.predict(self.X_test)
        
        plt.figure(figsize=(15, 5))
        
        # Plot 1: Predictions vs Actual
        plt.subplot(1, 3, 1)
        plt.scatter(self.y_test, y_pred, alpha=0.6)
        plt.plot([0, 1], [0, 1], 'r--', lw=2)
        plt.xlabel('Actual Risk')
        plt.ylabel('Predicted Risk')
        plt.title('Predictions vs Actual')
        plt.grid(True, alpha=0.3)
        
        # Plot 2: Residuals
        plt.subplot(1, 3, 2)
        residuals = y_pred - self.y_test
        plt.scatter(y_pred, residuals, alpha=0.6)
        plt.axhline(y=0, color='r', linestyle='--')
        plt.xlabel('Predicted Risk')
        plt.ylabel('Residuals')
        plt.title('Residual Plot')
        plt.grid(True, alpha=0.3)
        
        # Plot 3: Feature Importance (if Random Forest)
        plt.subplot(1, 3, 3)
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
            indices = np.argsort(importances)[::-1][:10]  # Top 10 features
            
            plt.bar(range(len(indices)), importances[indices])
            plt.xticks(range(len(indices)), [self.feature_names[i] for i in indices], rotation=45)
            plt.title('Feature Importance')
        else:
            # For linear regression, show coefficients
            coef = np.abs(self.model.coef_)
            indices = np.argsort(coef)[::-1][:10]
            
            plt.bar(range(len(indices)), coef[indices])
            plt.xticks(range(len(indices)), [self.feature_names[i] for i in indices], rotation=45)
            plt.title('Feature Coefficients (Absolute)')
        
        plt.tight_layout()
        plt.savefig('ml_model/model_performance.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("Visualizations saved to ml_model/model_performance.png")


def main():
    """
    Main training pipeline.
    """
    print("Starting Startup Risk Prediction Model Training...")
    print("=" * 60)
    
    # Initialize predictor
    predictor = StartupRiskPredictor()
    
    # Generate synthetic data
    df = predictor.generate_synthetic_data(n_samples=5000)
    
    # Preprocess data
    X, y = predictor.preprocess_data(df)
    
    # Train model
    score = predictor.train_model(X, y)
    
    # Save model
    predictor.save_model()
    
    # Create visualizations
    predictor.create_visualizations()
    
    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print(f"Final model R² score: {score:.4f}")
    print("Model saved as: ml_model/startup_risk_model.pkl")
    print("Performance charts saved as: ml_model/model_performance.png")


if __name__ == "__main__":
    main()
