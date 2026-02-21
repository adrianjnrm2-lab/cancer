"""
AI ML Models Module
Builds and trains machine learning models for oncology predictions
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, classification_report, roc_auc_score
import warnings
warnings.filterwarnings('ignore')

class TumorGrowthForecaster:
    """Predict tumor size over time"""
    
    def __init__(self):
        self.lr_model = LinearRegression()
        self.rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.feature_importance = None
        self.metrics = {}
    
    def train(self, X, y):
        """Train forecasting models"""
        print("\n" + "="*70)
        print("TRAINING TUMOR GROWTH FORECASTING")
        print("="*70)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Linear Regression
        self.lr_model.fit(X_train, y_train)
        lr_pred = self.lr_model.predict(X_test)
        lr_r2 = r2_score(y_test, lr_pred)
        print(f"  Linear Regression R² Score: {lr_r2:.4f}")
        
        # Random Forest
        self.rf_model.fit(X_train, y_train)
        rf_pred = self.rf_model.predict(X_test)
        rf_r2 = r2_score(y_test, rf_pred)
        rf_mse = mean_squared_error(y_test, rf_pred)
        print(f"  Random Forest R² Score: {rf_r2:.4f}")
        print(f"  Random Forest RMSE: {np.sqrt(rf_mse):.4f}")
        
        self.feature_importance = self.rf_model.feature_importances_
        self.metrics = {'lr_r2': lr_r2, 'rf_r2': rf_r2, 'rmse': np.sqrt(rf_mse)}
        
        return self
    
    def predict(self, X):
        """Predict tumor size"""
        # Use weighted ensemble: 40% Linear + 60% Random Forest
        lr_pred = self.lr_model.predict(X)
        rf_pred = self.rf_model.predict(X)
        return lr_pred * 0.4 + rf_pred * 0.6
    
    def forecast_future(self, X_last, days=30):
        """Forecast next 30 days"""
        future_predictions = []
        X_current = X_last.copy()
        
        for _ in range(days):
            pred = self.predict(X_current.reshape(1, -1))[0]
            future_predictions.append(pred)
            X_current = np.append(X_current[1:], pred)
        
        return np.array(future_predictions)


class TreatmentEffectivenessAnalyzer:
    """Analyze treatment effectiveness by cancer type"""
    
    def __init__(self):
        self.treatment_stats = None
        self.cancer_type_rankings = None
    
    def analyze(self, df):
        """Analyze treatment effectiveness"""
        print("\n" + "="*70)
        print("ANALYZING TREATMENT EFFECTIVENESS")
        print("="*70)
        
        # Group by treatment and cancer type
        if 'treatment_type' not in df.columns or 'tumor_size' not in df.columns:
            print("  Missing required columns")
            return None
        
        stats = []
        for treatment in df['treatment_type'].unique():
            treatment_data = df[df['treatment_type'] == treatment]
            
            tumors = treatment_data['tumor_size'].values
            if len(tumors) > 1:
                reduction = (tumors[0] - tumors[-1]) / max(tumors[0], 1) * 100
            else:
                reduction = 0
            
            survival_rate = treatment_data['survival_months'].mean() if 'survival_months' in df.columns else 0
            
            stats.append({
                'treatment': treatment,
                'avg_tumor_reduction_%': reduction,
                'avg_survival_months': survival_rate,
                'sample_count': len(treatment_data)
            })
        
        self.treatment_stats = pd.DataFrame(stats)
        print(f"✓ Analyzed {len(stats)} treatments")
        print(self.treatment_stats.to_string(index=False))
        
        return self.treatment_stats


class MutationResistanceClassifier:
    """Predict drug resistance based on mutations"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.feature_names = []
        self.model_performance = {}
    
    def train(self, X, y):
        """Train resistance classifier"""
        print("\n" + "="*70)
        print("TRAINING RESISTANCE CLASSIFIER")
        print("="*70)
        
        if len(np.unique(y)) < 2:
            print("  Insufficient classes for training")
            return None
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model.fit(X_train, y_train)
        
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test)
        
        print(f"  Training Accuracy: {train_score:.4f}")
        print(f"  Testing Accuracy: {test_score:.4f}")
        
        self.model_performance = {'train_acc': train_score, 'test_acc': test_score}
        
        return self
    
    def predict_resistance(self, X):
        """Predict resistance probability"""
        return self.model.predict_proba(X)[:, 1]
    
    def get_feature_importance(self):
        """Get feature importance"""
        return self.model.feature_importances_
    
    def get_mutation_frequencies(self, X, y):
        """Calculate mutation frequencies by resistance status"""
        frequencies = {}
        for i, feature_name in enumerate(self.feature_names):
            frequencies[feature_name] = {
                'resistant': X[y == 1, i].mean(),
                'sensitive': X[y == 0, i].mean()
            }
        return frequencies


class AIRiskScorer:
    """Compute AI risk score (0-100)"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.feature_importance = None
    
    def train(self, X, y_risk_level):
        """Train risk scorer"""
        print("\n" + "="*70)
        print("TRAINING AI RISK SCORER")
        print("="*70)
        
        self.model.fit(X, y_risk_level)
        self.feature_importance = self.model.feature_importances_
        
        print(f"✓ Risk scorer trained")
        print(f"  Top risk factors:")
        top_features = np.argsort(self.feature_importance)[-3:][::-1]
        for idx in top_features:
            print(f"    Feature {idx}: {self.feature_importance[idx]:.4f}")
        
        return self
    
    def compute_risk_score(self, tumor_size, cancer_type, mutations, resistance_prob):
        """Compute combined risk score (0-100)"""
        # Weighted factors
        size_risk = min(tumor_size / 100 * 30, 30)  # Up to 30 points
        mutation_risk = mutations * 20  # 0-20 points (0-5 mutations)
        resistance_risk = resistance_prob * 40  # 0-40 points
        cancer_type_risk = 10  # Base cancer type risk
        
        total_score = min(size_risk + mutation_risk + resistance_risk + cancer_type_risk, 100)
        
        return total_score
    
    @staticmethod
    def classify_risk(score):
        """Classify risk level"""
        if score < 33:
            return "Low"
        elif score < 67:
            return "Medium"
        else:
            return "High"


class VirtualClinicalTrialSimulator:
    """Simulate tumor response for multiple treatments"""
    
    def __init__(self):
        self.simulations = {}
    
    def simulate_treatment(self, initial_size, treatment_type, days=90, iterations=100):
        """Simulate tumor response with stochasticity"""
        print(f"\n  Simulating {treatment_type} ({days} days, {iterations} iterations)...")
        
        # Treatment efficacy profiles
        efficacy_profiles = {
            'No Treatment': {'decay': 0.02, 'growth': 0.08},
            'Chemotherapy': {'decay': 0.15, 'growth': 0.02},
            'Targeted Therapy': {'decay': 0.20, 'growth': 0.01},
            'Combination': {'decay': 0.30, 'growth': 0.00},
            'Immunotherapy': {'decay': 0.18, 'growth': 0.01},
        }
        
        profile = efficacy_profiles.get(treatment_type, {'decay': 0.10, 'growth': 0.05})
        
        trajectories = []
        for _ in range(iterations):
            tumor_sizes = [initial_size]
            for day in range(days):
                # Stochastic tumor dynamics
                decay = profile['decay'] * np.random.uniform(0.8, 1.2)
                growth = profile['growth'] * np.random.uniform(0.8, 1.2)
                
                new_size = tumor_sizes[-1] * (1 - decay + growth)
                tumor_sizes.append(max(new_size, 0.1))  # Can't go below 0.1
            
            trajectories.append(tumor_sizes)
        
        trajectories = np.array(trajectories)
        self.simulations[treatment_type] = {
            'trajectories': trajectories,
            'mean': trajectories.mean(axis=0),
            'std': trajectories.std(axis=0),
            'median': np.median(trajectories, axis=0)
        }
        
        return self.simulations[treatment_type]
    
    def compare_treatments(self, initial_size, treatments=['No Treatment', 'Chemotherapy', 'Combination'], days=90):
        """Compare multiple treatments"""
        print("\n" + "="*70)
        print("VIRTUAL CLINICAL TRIAL SIMULATION")
        print("="*70)
        
        for treatment in treatments:
            self.simulate_treatment(initial_size, treatment, days)
        
        return self.simulations


def main():
    """Test ML models"""
    # Create synthetic data
    n_samples = 200
    X = np.random.randn(n_samples, 5)
    y = X[:, 0] * 2 + X[:, 1] * 1.5 + np.random.randn(n_samples) * 0.5
    
    # Test Forecaster
    forecaster = TumorGrowthForecaster()
    forecaster.train(X, y)
    
    # Test Trial Simulator
    simulator = VirtualClinicalTrialSimulator()
    simulator.compare_treatments(1000, days=50)
    
    print("\n✓ All models trained successfully!")


if __name__ == '__main__':
    main()
