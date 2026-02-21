#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Enhanced Features Validation Script
Validates that all new features are properly integrated and functional
"""

import json
import sys
from pathlib import Path
from datetime import datetime

def check_file_exists(filepath: str) -> bool:
    """Check if file exists"""
    return Path(filepath).exists()

def check_imports():
    """Verify all new modules can be imported"""
    print("\n" + "="*60)
    print("CHECKING IMPORTS")
    print("="*60)
    
    modules = [
        ("ai_confidence", "ConfidenceCalculator"),
        ("ai_audit_log", "get_audit_logger"),
        ("ai_patient_timeline", "PatientTimeline"),
        ("ai_enhanced_components", "create_clinical_safety_banner"),
    ]
    
    all_ok = True
    for module_name, class_name in modules:
        try:
            module = __import__(module_name)
            if hasattr(module, class_name):
                print(f"✓ {module_name}.{class_name}")
            else:
                print(f"✗ {module_name}.{class_name} - Not found")
                all_ok = False
        except Exception as e:
            print(f"✗ {module_name} - Error: {e}")
            all_ok = False
    
    return all_ok

def check_config_files():
    """Verify configuration files exist"""
    print("\n" + "="*60)
    print("CHECKING CONFIGURATION FILES")
    print("="*60)
    
    files = {
        "config/data_provenance.json": "Data Provenance Configuration",
        "config/audit_log.json": "Audit Log File (will be created on first log)",
    }
    
    all_ok = True
    for filepath, desc in files.items():
        if check_file_exists(filepath):
            print(f"✓ {desc}: {filepath}")
        else:
            if "audit_log" in filepath:
                print(f"⚠ {desc}: {filepath} (will be created on first use)")
            else:
                print(f"✗ {desc}: {filepath}")
                all_ok = False
    
    return all_ok

def validate_data_provenance():
    """Validate data provenance configuration"""
    print("\n" + "="*60)
    print("VALIDATING DATA PROVENANCE")
    print("="*60)
    
    try:
        with open('config/data_provenance.json', 'r') as f:
            data = json.load(f)
        
        # Check required fields
        required = ["data_sources", "training_data_summary", "data_usage"]
        for field in required:
            if field in data:
                print(f"✓ {field}")
            else:
                print(f"✗ {field} - Missing")
                return False
        
        # Check data sources
        sources = data.get("data_sources", [])
        print(f"✓ Found {len(sources)} data sources")
        
        for source in sources:
            if all(k in source for k in ["name", "num_patients", "cancer_types"]):
                print(f"  ✓ {source['name']}: {source['num_patients']} patients")
            else:
                print(f"  ✗ Invalid source structure")
                return False
        
        return True
    except Exception as e:
        print(f"✗ Error validating provenance: {e}")
        return False

def test_confidence_calculator():
    """Test confidence calculator functionality"""
    print("\n" + "="*60)
    print("TESTING CONFIDENCE CALCULATOR")
    print("="*60)
    
    try:
        from ai_confidence import ConfidenceCalculator
        
        calc = ConfidenceCalculator(base_accuracy=85.0)
        
        # Test short-term prediction
        conf = calc.calculate_confidence_score(50000, 7)
        if 80 <= conf['score'] <= 100:
            print(f"✓ Short-term (7d) confidence: {conf['score']:.1f}%")
        else:
            print(f"✗ Short-term confidence out of range: {conf['score']:.1f}%")
            return False
        
        # Test medium-term prediction
        conf = calc.calculate_confidence_score(50000, 30)
        if 70 <= conf['score'] <= 100:
            print(f"✓ Medium-term (30d) confidence: {conf['score']:.1f}%")
        else:
            print(f"✗ Medium-term confidence out of range: {conf['score']:.1f}%")
            return False
        
        # Test long-term prediction
        conf = calc.calculate_confidence_score(50000, 90)
        if 50 <= conf['score'] <= 100:
            print(f"✓ Long-term (90d) confidence: {conf['score']:.1f}%")
        else:
            print(f"✗ Long-term confidence out of range: {conf['score']:.1f}%")
            return False
        
        # Test bounds
        bounds = calc.calculate_prediction_bounds(50000, 85.0)
        if bounds['lower_bound'] < bounds['prediction'] < bounds['upper_bound']:
            print(f"✓ Prediction bounds: {bounds['lower_bound']:.0f} - {bounds['upper_bound']:.0f}")
        else:
            print(f"✗ Invalid prediction bounds")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Error testing confidence calculator: {e}")
        return False

def test_audit_logger():
    """Test audit logger functionality"""
    print("\n" + "="*60)
    print("TESTING AUDIT LOGGER")
    print("="*60)
    
    try:
        from ai_audit_log import get_audit_logger, log_user_action, log_prediction
        
        logger = get_audit_logger()
        
        # Log test entry
        entry = log_user_action("Validation test", user="validator")
        if entry and "timestamp" in entry:
            print(f"✓ Logged test action: {entry['action']}")
        else:
            print(f"✗ Failed to log action")
            return False
        
        # Get logs
        logs = logger.get_logs(limit=10)
        if logs:
            print(f"✓ Retrieved {len(logs)} recent logs")
        else:
            print(f"✗ No logs found")
            return False
        
        # Get summary
        summary = logger.get_summary_stats()
        if summary and "total_logs" in summary:
            print(f"✓ Audit summary: {summary['total_logs']} total logs")
        else:
            print(f"✗ Failed to generate summary")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Error testing audit logger: {e}")
        return False

def test_timeline():
    """Test patient timeline functionality"""
    print("\n" + "="*60)
    print("TESTING PATIENT TIMELINE")
    print("="*60)
    
    try:
        from ai_patient_timeline import PatientTimeline, TimelineVisualizationHelper
        
        # Create a new timeline
        timeline = PatientTimeline("TEST-PATIENT-001")
        
        # Add events
        timeline.add_mutation_event("TP53", "TP53 Loss", 0.95)
        timeline.add_treatment_event("Chemotherapy", "High", 0.75)
        timeline.add_resistance_event("MDR", 0.65, ["Chemotherapy"])
        
        timeline_data = timeline.get_timeline()
        
        if timeline_data["total_events"] >= 4:  # Diagnosis + 3 added events
            print(f"✓ Timeline created with {timeline_data['total_events']} events")
        else:
            print(f"✗ Timeline has incorrect event count: {timeline_data['total_events']}")
            return False
        
        # Test visualization helper
        visualization = TimelineVisualizationHelper.format_for_display(timeline)
        if visualization and len(visualization["timeline_items"]) > 0:
            print(f"✓ Timeline visualization: {len(visualization['timeline_items'])} items")
        else:
            print(f"✗ Failed to create visualization")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Error testing timeline: {e}")
        return False

def test_app_imports():
    """Test that app.py imports correctly"""
    print("\n" + "="*60)
    print("TESTING APP IMPORTS")
    print("="*60)
    
    try:
        # Check app.py syntax
        with open('app.py', 'r', encoding='utf-8') as f:
            compile(f.read(), 'app.py', 'exec')
        print("✓ app.py compiles without syntax errors")
        
        # Try importing the enhanced components that app uses
        from ai_enhanced_components import (
            create_clinical_safety_banner,
            create_confidence_display_panel,
            create_model_card,
            create_audit_log_page
        )
        print("✓ All enhanced components import successfully")
        
        return True
    except SyntaxError as e:
        print(f"✗ Syntax error in app.py: {e}")
        return False
    except Exception as e:
        print(f"✗ Error testing app imports: {e}")
        return False

def main():
    """Run all validation checks"""
    print("\n" + "="*60)
    print("ENHANCED FEATURES VALIDATION")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    results = {
        "File Checks": check_file_exists('app.py') and check_file_exists('config/data_provenance.json'),
        "Imports": check_imports(),
        "Config Files": check_config_files(),
        "Data Provenance": validate_data_provenance(),
        "Confidence Calculator": test_confidence_calculator(),
        "Audit Logger": test_audit_logger(),
        "Patient Timeline": test_timeline(),
        "App Imports": test_app_imports()
    }
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")
    
    if failed == 0:
        print("✓ ALL VALIDATION CHECKS PASSED!")
        print("\nYour enhanced features are ready to use:")
        print("  1. Run: python app.py")
        print("  2. Open: http://localhost:8050")
        print("  3. Explore the new features:")
        print("     - Confidence & Uncertainty (auto-display)")
        print("     - Data Provenance (visible in main panel)")
        print("     - Clinical Safety Banner (top of page)")
        print("     - Patient Timeline (below main content)")
        print("     - Live Recalculation Toggle (left panel)")
        print("     - Model Card Tab (tab 7)")
        print("     - Audit Log Tab (tab 8)")
        return 0
    else:
        print("✗ SOME VALIDATION CHECKS FAILED")
        print("Please fix the issues above before running the app.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
