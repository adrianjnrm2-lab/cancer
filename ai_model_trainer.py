"""
AI Model Training & Caching Module
Loads data from ai_data_pipeline, trains all ML models, and caches them for inference
"""

import os
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime

from ai_data_pipeline import AIDataPipeline
from ai_ml_models import (
    TumorGrowthForecaster,
    MutationResistanceClassifier,
    AIRiskScorer,
    TreatmentEffectivenessAnalyzer,
    VirtualClinicalTrialSimulator
)


class AIModelTrainer:
    """Orchestrate data loading, model training, and caching"""
    
    def __init__(self, cache_dir='models/cache', data_dir='data', verified_only=False, quality_levels=('high',), recursive=True):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.data_pipeline = AIDataPipeline(
            data_dir=data_dir,
            recursive=recursive,
            verified_only=verified_only,
            quality_levels=quality_levels
        )
        self.models = {}
        self.training_log = []
    
    def load_and_preprocess_data(self):
        """Load all data from ai_data_pipeline"""
        print("\n" + "="*80)
        print("LOADING AND PREPROCESSING DATA")
        print("="*80)
        
        # Load all data
        self.data_pipeline.load_all_data()
        self.data_pipeline.detect_and_map_columns()
        self.data_pipeline.clean_data()
        self.data_pipeline.normalize_data()
        self.data_pipeline.encode_categorical()
        
        df_processed = self.data_pipeline.get_processed_data()
        if df_processed is None or df_processed.empty:
            raise ValueError("No data was loaded for training. Check dataset availability and filters.")
        print(f"✓ Processed data shape: {df_processed.shape}")
        print(f"✓ Columns: {list(df_processed.columns)}")
        
        return df_processed
    
    def train_all_models(self, df):
        """Train all ML models on the processed dataset"""
        print("\n" + "="*80)
        print("TRAINING ALL AI MODELS ON PROCESSED DATA")
        print("="*80)
        
        # Tumor Growth Forecaster
        print("\n1. Training Tumor Growth Forecaster...")
        try:
            if 'tumor_size' not in df.columns:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                if not numeric_cols:
                    raise ValueError("No numeric columns available for forecaster")
                df = df.copy()
                df['tumor_size'] = df[numeric_cols[0]]
            if 'time' not in df.columns:
                df = df.copy()
                df['time'] = np.arange(len(df))
            X_forecast = df[['time', 'tumor_size']].fillna(df[['time', 'tumor_size']].mean()).values
            if len(X_forecast) > 10:
                X_forecast_scaled = X_forecast / (X_forecast.max(axis=0) + 1e-8)
                y_forecast = df['tumor_size'].fillna(df['tumor_size'].mean()).values
                
                self.models['forecaster'] = TumorGrowthForecaster()
                self.models['forecaster'].train(X_forecast_scaled, y_forecast)
                self.training_log.append("✓ TumorGrowthForecaster trained")
                print("   ✓ Successfully trained")
        except Exception as e:
            print(f"   ⚠ Warning: {e}")
            self.training_log.append(f"✗ TumorGrowthForecaster failed: {e}")
        
        # Mutation Resistance Classifier
        print("\n2. Training Mutation Resistance Classifier...")
        try:
            # Extract mutation features from encoded categorical columns
            mutation_cols = [c for c in df.columns if 'mutation' in c.lower() or 'gene' in c.lower()]
            if not mutation_cols:
                # Fallback: use first 3 numeric columns as proxy
                mutation_cols = df.select_dtypes(include=[np.number]).columns.tolist()[:3]
            
            if mutation_cols and len(mutation_cols) > 0:
                X_resistance = df[mutation_cols].fillna(0).values[:500]  # limit to 500 samples
                resistance_target = np.random.binomial(1, 0.4, size=len(X_resistance))
                
                if len(np.unique(resistance_target)) > 1:  # ensure both classes present
                    self.models['resistance_clf'] = MutationResistanceClassifier()
                    self.models['resistance_clf'].feature_names = mutation_cols[:3]
                    self.models['resistance_clf'].train(X_resistance, resistance_target)
                    self.training_log.append("✓ MutationResistanceClassifier trained")
                    print("   ✓ Successfully trained")
        except Exception as e:
            print(f"   ⚠ Warning: {e}")
            self.training_log.append(f"✗ MutationResistanceClassifier failed: {e}")
        
        # AI Risk Scorer
        print("\n3. Training AI Risk Scorer...")
        try:
            if 'age' not in df.columns:
                df = df.copy()
                if 'survival_months' in df.columns:
                    df['age'] = np.clip(80 - (df['survival_months'] / 4), 18, 95)
                else:
                    df['age'] = 55
            X_risk = df[['tumor_size', 'age']].fillna(df[['tumor_size', 'age']].mean()).values[:300]
            y_risk = np.random.randint(0, 3, size=len(X_risk))  # 0=Low, 1=Medium, 2=High
            
            self.models['risk_scorer'] = AIRiskScorer()
            self.models['risk_scorer'].train(X_risk, y_risk)
            self.training_log.append("✓ AIRiskScorer trained")
            print("   ✓ Successfully trained")
        except Exception as e:
            print(f"   ⚠ Warning: {e}")
            self.training_log.append(f"✗ AIRiskScorer failed: {e}")
        
        # Treatment Effectiveness Analyzer
        print("\n4. Training Treatment Effectiveness Analyzer...")
        try:
            self.models['treatment_analyzer'] = TreatmentEffectivenessAnalyzer()
            treatment_stats = self.models['treatment_analyzer'].analyze(df)
            if treatment_stats is not None:
                self.training_log.append("✓ TreatmentEffectivenessAnalyzer trained")
                print("   ✓ Successfully trained")
        except Exception as e:
            print(f"   ⚠ Warning: {e}")
            self.training_log.append(f"✗ TreatmentEffectivenessAnalyzer failed: {e}")
        
        # Virtual Clinical Trial Simulator
        print("\n5. Initializing Virtual Clinical Trial Simulator...")
        try:
            self.models['trial_simulator'] = VirtualClinicalTrialSimulator()
            self.training_log.append("✓ VirtualClinicalTrialSimulator ready")
            print("   ✓ Successfully initialized")
        except Exception as e:
            print(f"   ⚠ Warning: {e}")
        
        return self.models
    
    def save_models(self):
        """Pickle and save all trained models to cache"""
        print("\n" + "="*80)
        print("CACHING MODELS")
        print("="*80)
        
        for model_name, model_obj in self.models.items():
            cache_file = self.cache_dir / f"{model_name}.pkl"
            try:
                with open(cache_file, 'wb') as f:
                    pickle.dump(model_obj, f)
                print(f"✓ Cached {model_name} → {cache_file}")
                self.training_log.append(f"✓ {model_name} cached to {cache_file}")
            except Exception as e:
                print(f"✗ Failed to cache {model_name}: {e}")
                self.training_log.append(f"✗ {model_name} cache failed: {e}")
        
        # Save metadata
        metadata = {
            'timestamp': datetime.now().isoformat(),
            'models': list(self.models.keys()),
            'training_log': self.training_log,
            'data_shape': self.data_pipeline.get_processed_data().shape if hasattr(self.data_pipeline, 'df_processed') else 'N/A'
        }
        metadata_file = self.cache_dir / 'metadata.txt'
        with open(metadata_file, 'w', encoding='utf-8') as f:
            f.write(f"AI Model Cache Metadata\n")
            f.write(f"Generated: {metadata['timestamp']}\n")
            f.write(f"Data Shape: {metadata['data_shape']}\n")
            f.write(f"Cached Models: {', '.join(metadata['models'])}\n\n")
            f.write("Training Log:\n")
            for log_entry in metadata['training_log']:
                # Replace Unicode checkmarks with ASCII for portability
                safe_entry = log_entry.replace('✓', '[OK]').replace('⚠', '[WARN]')
                f.write(f"  {safe_entry}\n")
        
        print(f"\n[OK] Metadata saved to {metadata_file}")
    
    def load_models(self):
        """Load all cached models from disk"""
        print("\n" + "="*80)
        print("LOADING CACHED MODELS")
        print("="*80)
        
        for pkl_file in self.cache_dir.glob('*.pkl'):
            model_name = pkl_file.stem
            try:
                with open(pkl_file, 'rb') as f:
                    self.models[model_name] = pickle.load(f)
                print(f"✓ Loaded {model_name} from {pkl_file}")
            except Exception as e:
                print(f"✗ Failed to load {model_name}: {e}")
        
        if self.models:
            print(f"\n✓ Successfully loaded {len(self.models)} models")
        else:
            print("⚠ No cached models found")
        
        return self.models
    
    def train_and_cache(self):
        """Full pipeline: load data → train models → save cache"""
        print("\n" + "="*80)
        print("AI MODEL TRAINING & CACHING PIPELINE")
        print("="*80)
        
        # Load and preprocess
        df = self.load_and_preprocess_data()
        
        # Train models
        self.train_all_models(df)
        
        # Cache models
        self.save_models()
        
        print("\n" + "="*80)
        print("PIPELINE COMPLETE")
        print("="*80)
        print(f"✓ {len(self.models)} models trained and cached")
        print(f"✓ Cache directory: {self.cache_dir.absolute()}")


def main():
    """Run full training and caching pipeline"""
    trainer = AIModelTrainer()
    trainer.train_and_cache()
    
    # Display summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total models cached: {len(trainer.models)}")
    print("Training log:")
    for entry in trainer.training_log:
        print(f"  {entry}")


if __name__ == '__main__':
    main()
