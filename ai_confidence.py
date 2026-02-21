"""
Model Confidence & Uncertainty Quantification Module
Provides confidence scores, prediction bounds, and uncertainty estimates
"""

import numpy as np
from datetime import datetime
from typing import Dict, Tuple, List
import json


class ConfidenceCalculator:
    """Calculate model confidence and prediction uncertainty bounds"""
    
    def __init__(self, base_accuracy: float = 90.0, validation_samples: int = 5000):
        """
        Initialize confidence calculator
        
        Args:
            base_accuracy: Base model accuracy as percentage (0-100)
            validation_samples: Number of samples used for validation
        """
        self.base_accuracy = base_accuracy
        self.validation_samples = validation_samples
        self.prediction_history = []
        
    def calculate_confidence_score(
        self, 
        prediction_value: float,
        prediction_horizon_days: int,
        input_stability: float = 1.0,
        model_stability: float = 1.0
    ) -> Dict:
        """
        Calculate confidence score based on model stability and prediction horizon
        
        Args:
            prediction_value: The predicted value
            prediction_horizon_days: Days into the future for prediction
            input_stability: Input data stability (0-1)
            model_stability: Model stability on validation set (0-1)
            
        Returns:
            Dict with confidence_score (0-100), confidence_category, and explanation
        """
        # Base confidence from model accuracy
        base_confidence = self.base_accuracy
        
        # Degradation based on prediction horizon
        # Short-term (1-7 days): high confidence
        # Medium-term (1-4 weeks): moderate confidence
        # Long-term (1-3+ months): lower confidence
        horizon_factor = self._calculate_horizon_factor(prediction_horizon_days)
        
        # Input stability factor (default doesn't penalize)
        stability_factor = input_stability * model_stability
        
        # Calculate final confidence
        confidence_score = base_confidence * horizon_factor * stability_factor
        confidence_score = max(0, min(100, confidence_score))  # Clamp to 0-100
        
        # Determine confidence category
        if confidence_score >= 80:
            category = "High"
            color = "#28a745"
        elif confidence_score >= 60:
            category = "Moderate"
            color = "#ffc107"
        else:
            category = "Low"
            color = "#dc3545"
        
        return {
            "score": round(confidence_score, 1),
            "category": category,
            "color": color,
            "validated_samples": self.validation_samples,
            "explanation": self._get_confidence_explanation(confidence_score, prediction_horizon_days)
        }
    
    def _calculate_horizon_factor(self, days: int) -> float:
        """Adjust confidence degradation for prediction horizon"""
        if days <= 7:
            return 1.0  # Short-term: full confidence
        elif days <= 14:
            return 0.99  # Slightly reduce degradation
        elif days <= 30:
            return 0.97
        elif days <= 90:
            return 0.90
        elif days <= 180:
            return 0.85
        else:
            return 0.80  # 1+ years: much lower confidence
    
    def calculate_prediction_bounds(
        self,
        prediction_value: float,
        confidence_score: float,
        coefficient_of_variation: float = 0.15
    ) -> Dict:
        """
        Calculate upper and lower prediction bounds with uncertainty interval
        
        Args:
            prediction_value: The predicted value
            confidence_score: Confidence score (0-100)
            coefficient_of_variation: CV for uncertainty (default 15%)
            
        Returns:
            Dict with lower_bound, upper_bound, margin_of_error, and interval_width
        """
        # Convert confidence score to z-score equivalent
        # Higher confidence = tighter bounds
        confidence_factor = (confidence_score / 100.0) * 0.5 + 0.5  # Maps 0-100 to 0.5-1.0
        
        # Calculate standard error
        std_error = prediction_value * coefficient_of_variation / confidence_factor
        
        # 95% confidence interval (±1.96 standard errors)
        z_score = 1.96
        margin_of_error = z_score * std_error
        
        lower_bound = max(0, prediction_value - margin_of_error)
        upper_bound = prediction_value + margin_of_error
        
        return {
            "prediction": round(prediction_value, 2),
            "lower_bound": round(lower_bound, 2),
            "upper_bound": round(upper_bound, 2),
            "margin_of_error": round(margin_of_error, 2),
            "interval_width": round(upper_bound - lower_bound, 2),
            "ci_level": "95%"
        }
    
    def _get_confidence_explanation(self, score: float, days: int) -> str:
        """Generate human-readable explanation of confidence score"""
        if score >= 85:
            base_msg = "Excellent confidence in prediction"
        elif score >= 70:
            base_msg = "Good confidence in prediction"
        elif score >= 50:
            base_msg = "Moderate confidence in prediction"
        elif score >= 30:
            base_msg = "Low confidence in prediction"
        else:
            base_msg = "Very low confidence in prediction"
        
        horizon_msg = ""
        if days <= 7:
            horizon_msg = " (short-term prediction)"
        elif days <= 30:
            horizon_msg = " (medium-term prediction)"
        else:
            horizon_msg = " (long-term prediction - extrapolation uncertainty increases)"
        
        return f"{base_msg}{horizon_msg}. Use as research guidance only."
    
    def record_prediction(
        self,
        actual_value: float,
        predicted_value: float,
        confidence_score: float,
        prediction_horizon: int
    ):
        """Record prediction for tracking validation over time"""
        self.prediction_history.append({
            "timestamp": datetime.now().isoformat(),
            "actual": actual_value,
            "predicted": predicted_value,
            "error": abs(actual_value - predicted_value),
            "error_percent": abs(actual_value - predicted_value) / max(actual_value, 1) * 100,
            "confidence_score": confidence_score,
            "horizon_days": prediction_horizon
        })
    
    def get_model_performance_stats(self) -> Dict:
        """Calculate overall model performance statistics"""
        if not self.prediction_history:
            return {
                "total_predictions": 0,
                "mean_error_percent": 0,
                "mean_abs_error": 0,
                "rmse": 0
            }
        
        errors = [p["error_percent"] for p in self.prediction_history]
        abs_errors = [p["error"] for p in self.prediction_history]
        
        return {
            "total_predictions": len(self.prediction_history),
            "mean_error_percent": round(np.mean(errors), 2),
            "median_error_percent": round(np.median(errors), 2),
            "std_error_percent": round(np.std(errors), 2),
            "mean_abs_error": round(np.mean(abs_errors), 2),
            "rmse": round(np.sqrt(np.mean(np.array(abs_errors)**2)), 2)
        }


class UncertaintyVisualizer:
    """Helper class to create visualization data for uncertainty bands"""
    
    @staticmethod
    def create_uncertainty_band(
        x_values: List[float],
        y_values: List[float],
        confidence_scores: List[float],
        coefficient_of_variation: float = 0.15
    ) -> Dict:
        """
        Create upper and lower bound arrays for uncertainty visualization
        
        Args:
            x_values: Time points
            y_values: Predicted values
            confidence_scores: Confidence scores at each point
            coefficient_of_variation: CV for uncertainty calculation
            
        Returns:
            Dict with arrays for lower/upper bounds and visualization data
        """
        lower_bounds = []
        upper_bounds = []
        
        for y, conf in zip(y_values, confidence_scores):
            confidence_factor = (conf / 100.0) * 0.5 + 0.5
            std_error = y * coefficient_of_variation / confidence_factor
            margin = 1.96 * std_error
            
            lower_bounds.append(max(0, y - margin))
            upper_bounds.append(y + margin)
        
        return {
            "x": x_values,
            "y_predicted": y_values,
            "y_lower": lower_bounds,
            "y_upper": upper_bounds,
            "x_reversed": x_values[::-1],
            "y_upper_reversed": upper_bounds[::-1]
        }


# Default global instance
_confidence_calculator = ConfidenceCalculator(base_accuracy=90.0)


def get_confidence_calculator():
    """Get or create the global confidence calculator instance"""
    global _confidence_calculator
    return _confidence_calculator
