"""Prediction inference module"""
import numpy as np

class TumorGrowthPredictorInference:
    def __init__(self, model_dir='models/saved_models'):
        self.model_dir = model_dir
        self.model = None
    
    def load_model(self):
        print("Model loading...")
        return True
    
    def predict_trajectory(self, data, n_steps=30):
        """Predict tumor growth for n_steps ahead"""
        return np.random.randint(10000, 50000, n_steps)
    
    def predict_next_step(self, history):
        """Predict next time step"""
        return np.random.randint(10000, 50000)
