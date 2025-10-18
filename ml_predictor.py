import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, accuracy_score
import joblib
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple

class MLPatchPredictor:
    """Advanced ML-based patch priority and scheduling predictor"""
    
    def __init__(self):
        self.risk_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.priority_model = GradientBoostingClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        self.model_path = "models/"
        
        # Create models directory
        os.makedirs(self.model_path, exist_ok=True)
        
        # Try to load existing models
        self.load_models()
    
    def prepare_features(self, vulnerabilities: List[Dict[str, Any]]) -> pd.DataFrame:
        """Prepare features for ML models"""
        df = pd.DataFrame(vulnerabilities)
        
        # Feature engineering
        df['days_since_seen'] = df['last_seen'].apply(
            lambda x: (datetime.now() - datetime.strptime(x, '%Y-%m-%d %H:%M:%S')).days
        )
        
        # Encode categorical variables
        categorical_cols = ['system_usage_pattern', 'system_criticality']
        for col in categorical_cols:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
                df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(df[col])
            else:
                df[f'{col}_encoded'] = self.label_encoders[col].transform(df[col])
        
        # Create interaction features
        df['cvss_exploit_interaction'] = df['cvss_score'] * df['exploit_available'].astype(int)
        df['criticality_cvss_interaction'] = df['system_criticality_encoded'] * df['cvss_score']
        
        # Select features for modeling
        feature_cols = [
            'cvss_score', 'exploit_available', 'days_since_seen',
            'system_usage_pattern_encoded', 'system_criticality_encoded',
            'cvss_exploit_interaction', 'criticality_cvss_interaction'
        ]
        
        return df[feature_cols].fillna(0)
    
    def generate_training_data(self, n_samples: int = 1000) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray]:
        """Generate synthetic training data for ML models"""
        np.random.seed(42)
        
        # Generate synthetic vulnerability data
        data = []
        for _ in range(n_samples):
            cvss = np.random.uniform(1.0, 10.0)
            exploit_available = np.random.choice([0, 1], p=[0.7, 0.3])
            days_since = np.random.randint(1, 365)
            usage_pattern = np.random.choice([0, 1, 2, 3])  # high, medium, low, variable
            criticality = np.random.choice([0, 1, 2])  # high, medium, low
            
            # Calculate synthetic risk score (target)
            risk_score = cvss
            if exploit_available:
                risk_score += 2.0
            
            criticality_multiplier = [1.3, 1.0, 0.7][criticality]
            risk_score *= criticality_multiplier
            
            # Add some noise and cap at 10
            risk_score += np.random.normal(0, 0.5)
            risk_score = min(max(risk_score, 0), 10)
            
            # Calculate priority (0=low, 1=medium, 2=high, 3=critical)
            if risk_score >= 8.0 or exploit_available:
                priority = 3  # critical
            elif risk_score >= 6.0:
                priority = 2  # high
            elif risk_score >= 4.0:
                priority = 1  # medium
            else:
                priority = 0  # low
            
            # Create interaction features
            cvss_exploit_interaction = cvss * exploit_available
            criticality_cvss_interaction = criticality * cvss
            
            data.append({
                'cvss_score': cvss,
                'exploit_available': exploit_available,
                'days_since_seen': days_since,
                'system_usage_pattern_encoded': usage_pattern,
                'system_criticality_encoded': criticality,
                'cvss_exploit_interaction': cvss_exploit_interaction,
                'criticality_cvss_interaction': criticality_cvss_interaction,
                'risk_score': risk_score,
                'priority': priority
            })
        
        df = pd.DataFrame(data)
        feature_cols = [
            'cvss_score', 'exploit_available', 'days_since_seen',
            'system_usage_pattern_encoded', 'system_criticality_encoded',
            'cvss_exploit_interaction', 'criticality_cvss_interaction'
        ]
        
        X = df[feature_cols]
        y_risk = df['risk_score'].values
        y_priority = df['priority'].values
        
        return X, y_risk, y_priority
    
    def train_models(self):
        """Train ML models with synthetic data"""
        print("Training ML models...")
        
        # Generate training data
        X, y_risk, y_priority = self.generate_training_data()
        
        # Split data
        X_train, X_test, y_risk_train, y_risk_test, y_priority_train, y_priority_test = train_test_split(
            X, y_risk, y_priority, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train risk prediction model
        self.risk_model.fit(X_train_scaled, y_risk_train)
        risk_pred = self.risk_model.predict(X_test_scaled)
        risk_mse = mean_squared_error(y_risk_test, risk_pred)
        
        # Train priority classification model
        self.priority_model.fit(X_train_scaled, y_priority_train)
        priority_pred = self.priority_model.predict(X_test_scaled)
        priority_acc = accuracy_score(y_priority_test, priority_pred)
        
        self.is_trained = True
        
        print(f"Risk Model MSE: {risk_mse:.3f}")
        print(f"Priority Model Accuracy: {priority_acc:.3f}")
        
        # Save models
        self.save_models()
        
        return {
            'risk_mse': risk_mse,
            'priority_accuracy': priority_acc
        }
    
    def predict_risk_and_priority(self, vulnerabilities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Predict risk scores and priorities using ML models"""
        if not self.is_trained:
            self.train_models()
        
        if not vulnerabilities:
            return []
        
        # Prepare features
        X = self.prepare_features(vulnerabilities)
        X_scaled = self.scaler.transform(X)
        
        # Make predictions
        risk_scores = self.risk_model.predict(X_scaled)
        priorities = self.priority_model.predict(X_scaled)
        
        # Get feature importance for explainability
        risk_importance = self.risk_model.feature_importances_
        priority_importance = self.priority_model.feature_importances_
        
        results = []
        for i, vuln in enumerate(vulnerabilities):
            priority_labels = ['low', 'medium', 'high', 'critical']
            
            result = {
                **vuln,
                'ml_risk_score': float(np.clip(risk_scores[i], 0, 10)),
                'ml_priority': priority_labels[priorities[i]],
                'confidence': float(np.max(self.priority_model.predict_proba(X_scaled[i:i+1]))),
                'feature_importance': {
                    'risk': dict(zip(X.columns, risk_importance)),
                    'priority': dict(zip(X.columns, priority_importance))
                }
            }
            results.append(result)
        
        return results
    
    def save_models(self):
        """Save trained models to disk"""
        joblib.dump(self.risk_model, f"{self.model_path}/risk_model.pkl")
        joblib.dump(self.priority_model, f"{self.model_path}/priority_model.pkl")
        joblib.dump(self.scaler, f"{self.model_path}/scaler.pkl")
        joblib.dump(self.label_encoders, f"{self.model_path}/label_encoders.pkl")
    
    def load_models(self):
        """Load trained models from disk"""
        try:
            self.risk_model = joblib.load(f"{self.model_path}/risk_model.pkl")
            self.priority_model = joblib.load(f"{self.model_path}/priority_model.pkl")
            self.scaler = joblib.load(f"{self.model_path}/scaler.pkl")
            self.label_encoders = joblib.load(f"{self.model_path}/label_encoders.pkl")
            self.is_trained = True
            print("ML models loaded successfully")
        except FileNotFoundError:
            print("No pre-trained models found. Will train on first use.")
    
    def get_model_insights(self) -> Dict[str, Any]:
        """Get insights about the trained models"""
        if not self.is_trained:
            return {"error": "Models not trained yet"}
        
        feature_names = [
            'cvss_score', 'exploit_available', 'days_since_seen',
            'system_usage_pattern_encoded', 'system_criticality_encoded',
            'cvss_exploit_interaction', 'criticality_cvss_interaction'
        ]
        
        return {
            'risk_model_importance': dict(zip(feature_names, self.risk_model.feature_importances_)),
            'priority_model_importance': dict(zip(feature_names, self.priority_model.feature_importances_)),
            'model_types': {
                'risk': 'Random Forest Regressor',
                'priority': 'Gradient Boosting Classifier'
            },
            'training_status': 'trained' if self.is_trained else 'not_trained'
        }