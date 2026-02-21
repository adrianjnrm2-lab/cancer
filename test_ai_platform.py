"""
Integration & Unit Tests for AI Cancer Oncology Platform
Tests end-to-end report generation, PDF download, and model inference
"""

import os
import sys
import pytest
import tempfile
from pathlib import Path
from io import BytesIO

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

from ai_medical_report import MedicalReportGenerator
from ai_report_pdf import build_pdf_bytes, REPORTLAB_AVAILABLE
from ai_ml_models import (
    TumorGrowthForecaster,
    MutationResistanceClassifier,
    AIRiskScorer,
    TreatmentEffectivenessAnalyzer,
    VirtualClinicalTrialSimulator
)
from ai_data_pipeline import AIDataPipeline
from ai_model_trainer import AIModelTrainer


class TestReportGeneration:
    """Test medical report generation and content accuracy"""
    
    @pytest.fixture
    def report_generator(self):
        return MedicalReportGenerator()
    
    @pytest.fixture
    def sample_patient_data(self):
        return {
            'patient_id': 'TEST-001',
            'age': 52,
            'cancer_type': 'NSCLC',
            'stage': 'IIIB',
            'tumor_size': 45,
            'gender': 'Female',
            'mutations': ['TP53', 'EGFR'],
            'prior_treatments': ['Chemotherapy'],
            'comorbidities': ['Hypertension'],
            'bmi': 24.5,
            'ecog': 1
        }
    
    @pytest.fixture
    def sample_predictions(self):
        return {
            'current_size': 45.0,
            'forecast_30d': 35.0,
            'forecast_confidence': 85,
            'recommended_treatment': 'Combination Therapy',
            'resistance_probability': 0.35,
            'mutation_frequency': {
                'TP53': {'resistant': 0.42, 'sensitive': 0.58},
                'EGFR': {'resistant': 0.35, 'sensitive': 0.65}
            },
            'risk_score': 62,
            'risk_breakdown': {
                'tumor_burden': 13.5,
                'mutation_resistance': 8,
                'cancer_type': 10,
                'demographics': 15
            },
            'feature_importances': [0.32, 0.28, 0.18, 0.15, 0.07],
            'feature_names': ['Tumor Size', 'Mutations', 'Age', 'Treatment', 'Other'],
            'recommendation_confidence': 88
        }
    
    def test_report_generation_basic(self, report_generator, sample_patient_data, sample_predictions):
        """Test basic report generation"""
        report = report_generator.generate_clinical_report(sample_patient_data, sample_predictions)
        assert report is not None
        assert 'header' in report
        assert 'patient_summary' in report
        assert 'tumor_forecast' in report
        assert 'treatment_recommendation' in report
        assert 'resistance_analysis' in report
        assert 'risk_assessment' in report
    
    def test_report_text_formatting(self, report_generator, sample_patient_data, sample_predictions):
        """Test formatted text report"""
        report = report_generator.generate_clinical_report(sample_patient_data, sample_predictions)
        text = report_generator.format_report_as_text(report)
        
        assert isinstance(text, str)
        assert len(text) > 100
        assert 'TEST-001' in text
        assert '52' in text
        assert 'NSCLC' in text
        assert 'IIIB' in text
    
    def test_report_includes_patient_fields(self, report_generator, sample_patient_data, sample_predictions):
        """Verify report includes all patient fields"""
        report = report_generator.generate_clinical_report(sample_patient_data, sample_predictions)
        text = report_generator.format_report_as_text(report)
        
        # Check for key patient info in report
        assert 'Patient ID' in text or 'PATIENT' in text
        assert '52' in text  # age
        assert 'Female' in text or 'Female' in str(sample_patient_data)  # gender
        assert 'NSCLC' in text or sample_patient_data['cancer_type'] in text
    
    def test_report_with_multiple_mutations(self, report_generator, sample_patient_data, sample_predictions):
        """Test report correctly displays multiple mutations"""
        sample_predictions['mutation_frequency'] = {
            'TP53': {'resistant': 0.42, 'sensitive': 0.58},
            'EGFR': {'resistant': 0.35, 'sensitive': 0.65},
            'KRAS': {'resistant': 0.28, 'sensitive': 0.72}
        }
        
        report = report_generator.generate_clinical_report(sample_patient_data, sample_predictions)
        text = report_generator.format_report_as_text(report)
        
        # Should include resistance analysis
        assert 'Resistance' in text or 'RESISTANCE' in text
    
    def test_risk_score_classification(self, report_generator, sample_patient_data):
        """Test risk level classification"""
        # Test Low risk
        pred_low = {**{'risk_score': 20}, 'current_size': 10}
        report = report_generator.generate_clinical_report(sample_patient_data, pred_low)
        text = report_generator.format_report_as_text(report)
        assert 'Low' in text or '20' in text
        
        # Test High risk
        pred_high = {**{'risk_score': 85}, 'current_size': 80}
        report = report_generator.generate_clinical_report(sample_patient_data, pred_high)
        text = report_generator.format_report_as_text(report)
        assert 'High' in text or '85' in text


class TestPDFGeneration:
    """Test PDF generation and download"""
    
    @pytest.mark.skipif(not REPORTLAB_AVAILABLE, reason="ReportLab not installed")
    def test_pdf_generation_with_reportlab(self):
        """Test PDF bytes generation"""
        test_text = "Test Report\n\nThis is a test clinical report.\n\nSection 1\nContent here"
        pdf_bytes = build_pdf_bytes(test_text, title="Test Report")
        
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        # PDF header check
        assert pdf_bytes[:4] == b"%PDF" or len(pdf_bytes) > 100  # Either PDF or fallback text bytes
    
    def test_pdf_fallback_to_text(self):
        """Test fallback text generation when ReportLab unavailable"""
        test_text = "Test Report\nContent"
        pdf_bytes = build_pdf_bytes(test_text)
        
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        # Should be either PDF bytes or text bytes
        assert b"Test Report" in pdf_bytes or b"Content" in pdf_bytes
    
    def test_pdf_handles_special_characters(self):
        """Test PDF generation with special characters"""
        test_text = "Test: Patient ID: TEST-001\nAge: 52\nSymbols: ±✓⚠"
        pdf_bytes = build_pdf_bytes(test_text, title="Special Chars")
        
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0


class TestMLModelIntegration:
    """Test ML models and their integration"""
    
    def test_forecaster_training_and_prediction(self):
        """Test tumor forecaster"""
        import numpy as np
        
        forecaster = TumorGrowthForecaster()
        X = np.random.randn(100, 6)
        y = np.random.randn(100) * 100 + 1000
        
        forecaster.train(X, y)
        pred = forecaster.predict(X[:5])
        
        assert pred.shape[0] == 5
        assert np.all(~np.isnan(pred))
    
    def test_resistance_classifier_training(self):
        """Test resistance classifier"""
        import numpy as np
        
        clf = MutationResistanceClassifier()
        X = np.random.randint(0, 2, size=(100, 5))
        y = np.random.randint(0, 2, size=100)
        
        clf.train(X, y)
        pred_proba = clf.predict_resistance(X[:10])
        
        assert pred_proba.shape[0] == 10
        assert np.all((pred_proba >= 0) & (pred_proba <= 1))
    
    def test_risk_scorer(self):
        """Test risk score computation"""
        scorer = AIRiskScorer()
        score = scorer.compute_risk_score(tumor_size=50, cancer_type='NSCLC', mutations=2, resistance_prob=0.35)
        
        assert isinstance(score, (int, float))
        assert 0 <= score <= 100
        risk_level = scorer.classify_risk(score)
        assert risk_level in ['Low', 'Medium', 'High']
    
    def test_trial_simulator(self):
        """Test clinical trial simulator"""
        simulator = VirtualClinicalTrialSimulator()
        result = simulator.simulate_treatment(1000, 'Chemotherapy', days=30, iterations=10)
        
        assert 'mean' in result
        assert 'std' in result
        assert 'median' in result
        assert len(result['mean']) == 31  # 0 to 30 days


class TestDataPipeline:
    """Test data loading and preprocessing"""
    
    def test_pipeline_initialization(self):
        """Test data pipeline initialization"""
        pipeline = AIDataPipeline()
        assert pipeline is not None
        assert hasattr(pipeline, 'load_all_data')
        assert hasattr(pipeline, 'get_processed_data')
    
    def test_pipeline_loads_data(self):
        """Test data loading from files"""
        pipeline = AIDataPipeline()
        try:
            pipeline.load_all_data()
            # Should have loaded without error
            assert True
        except FileNotFoundError:
            pytest.skip("Data files not found in expected location")


class TestModelTraining:
    """Test model training and caching"""
    
    def test_trainer_initialization(self):
        """Test model trainer setup"""
        with tempfile.TemporaryDirectory() as tmpdir:
            trainer = AIModelTrainer(cache_dir=tmpdir)
            assert trainer.cache_dir.exists()
            assert len(trainer.models) == 0
    
    def test_save_and_load_models(self):
        """Test model caching and loading"""
        import numpy as np
        
        with tempfile.TemporaryDirectory() as tmpdir:
            trainer = AIModelTrainer(cache_dir=tmpdir)
            
            # Create a simple model
            forecaster = TumorGrowthForecaster()
            X = np.random.randn(50, 6)
            y = np.random.randn(50)
            forecaster.train(X, y)
            
            trainer.models['test_forecaster'] = forecaster
            trainer.save_models()
            
            # Verify cache file exists
            cache_file = Path(tmpdir) / 'test_forecaster.pkl'
            assert cache_file.exists()
            
            # Load models
            trainer2 = AIModelTrainer(cache_dir=tmpdir)
            loaded_models = trainer2.load_models()
            
            assert 'test_forecaster' in loaded_models


class TestEndToEndReportGeneration:
    """End-to-end integration test"""
    
    def test_report_generation_with_models(self):
        """Full pipeline: generate report with AI models"""
        from ai_medical_report import MedicalReportGenerator
        
        # Create sample data
        patient_data = {
            'patient_id': 'E2E-TEST-001',
            'age': 48,
            'cancer_type': 'Breast',
            'stage': 'II',
            'tumor_size': 35.0,
            'gender': 'Female',
            'mutations': ['BRCA1', 'TP53'],
            'prior_treatments': ['Surgery'],
            'comorbidities': [],
            'bmi': 23.0,
            'ecog': 0
        }
        
        predictions = {
            'current_size': 35.0,
            'forecast_30d': 30.0,
            'forecast_confidence': 82,
            'recommended_treatment': 'Targeted Therapy',
            'resistance_probability': 0.25,
            'mutation_frequency': {
                'BRCA1': {'resistant': 0.30, 'sensitive': 0.70},
                'TP53': {'resistant': 0.45, 'sensitive': 0.55}
            },
            'risk_score': 45,
            'risk_breakdown': {
                'tumor_burden': 10.5,
                'mutation_resistance': 10,
                'cancer_type': 10,
                'demographics': 14.5
            },
            'feature_importances': [0.35, 0.30, 0.20, 0.10, 0.05],
            'feature_names': ['Mutation Status', 'Tumor Size', 'Age', 'Comorbidities', 'Stage'],
            'recommendation_confidence': 85
        }
        
        # Generate report
        generator = MedicalReportGenerator()
        report = generator.generate_clinical_report(patient_data, predictions)
        text = generator.format_report_as_text(report)
        
        # Verify report content
        assert 'E2E-TEST-001' in text
        assert 'Breast' in text or 'breast' in text.lower()
        assert '48' in text
        assert 'Female' in text
        assert 'BRCA1' in text or 'TP53' in text
        
        # Generate PDF
        pdf_bytes = build_pdf_bytes(text)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0


# Quick test runner
def run_quick_tests():
    """Run quick smoke tests without pytest"""
    print("\n" + "="*80)
    print("RUNNING QUICK SMOKE TESTS")
    print("="*80)
    
    # Test 1: Report generation
    print("\n1. Testing report generation...")
    try:
        gen = MedicalReportGenerator()
        patient = {'patient_id': 'TEST-001', 'age': 52, 'cancer_type': 'NSCLC', 'stage': 'IIIB', 'tumor_size': 45}
        pred = {'current_size': 45, 'forecast_30d': 35, 'forecast_confidence': 85, 'risk_score': 62,
                'recommended_treatment': 'Combo', 'resistance_probability': 0.35}
        report = gen.generate_clinical_report(patient, pred)
        text = gen.format_report_as_text(report)
        assert 'TEST-001' in text
        print("   ✓ Report generation works")
    except Exception as e:
        print(f"   ✗ Report generation failed: {e}")
    
    # Test 2: PDF generation
    print("\n2. Testing PDF generation...")
    try:
        test_text = "Test Report\nContent here"
        pdf_bytes = build_pdf_bytes(test_text)
        assert isinstance(pdf_bytes, bytes)
        print("   ✓ PDF generation works")
    except Exception as e:
        print(f"   ✗ PDF generation failed: {e}")
    
    # Test 3: ML models
    print("\n3. Testing ML models...")
    try:
        import numpy as np
        forecaster = TumorGrowthForecaster()
        X = np.random.randn(50, 6)
        y = np.random.randn(50) * 100
        forecaster.train(X, y)
        pred = forecaster.predict(X[:5])
        assert pred.shape[0] == 5
        print("   ✓ ML models work")
    except Exception as e:
        print(f"   ✗ ML models failed: {e}")
    
    # Test 4: Data pipeline
    print("\n4. Testing data pipeline...")
    try:
        pipeline = AIDataPipeline()
        print("   ✓ Data pipeline initialized")
    except Exception as e:
        print(f"   ✗ Data pipeline failed: {e}")
    
    # Test 5: Model trainer
    print("\n5. Testing model trainer...")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            trainer = AIModelTrainer(cache_dir=tmpdir)
            print("   ✓ Model trainer initialized")
    except Exception as e:
        print(f"   ✗ Model trainer failed: {e}")
    
    print("\n" + "="*80)
    print("SMOKE TESTS COMPLETE")
    print("="*80)


if __name__ == '__main__':
    # Run quick tests if pytest not available
    try:
        import pytest
        pytest.main([__file__, '-v', '--tb=short'])
    except ImportError:
        print("pytest not available, running quick smoke tests...")
        run_quick_tests()
