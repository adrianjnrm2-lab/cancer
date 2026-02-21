"""
Dashboard utilities for loading and validating biotech dashboard sections
"""

import pandas as pd
from pathlib import Path
import json

class DashboardDataLoader:
    """Loads and validates data for all dashboard sections"""
    
    @staticmethod
    def load_tumor_growth():
        """Load tumor growth curves data"""
        filepath = Path("data/tumor_growth.csv")
        if not filepath.exists():
            return None, f"File not found: {filepath}"
        try:
            df = pd.read_csv(filepath)
            required_cols = ['day', 'treatment', 'tumor_size']
            if not all(col in df.columns for col in required_cols):
                return None, f"Missing required columns. Expected: {required_cols}"
            return df, "OK"
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def load_treatment_comparison():
        """Load treatment comparison data"""
        filepath = Path("data/treatment_comparison.csv")
        if not filepath.exists():
            return None, f"File not found: {filepath}"
        try:
            df = pd.read_csv(filepath)
            required_cols = ['treatment', 'effect']
            if not all(col in df.columns for col in required_cols):
                return None, f"Missing required columns. Expected: {required_cols}"
            return df, "OK"
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def load_mutation_resistance():
        """Load mutation and resistance data"""
        filepath = Path("data/mutation_resistance.csv")
        if not filepath.exists():
            return None, f"File not found: {filepath}"
        try:
            df = pd.read_csv(filepath)
            required_cols = ['gene', 'mutation_type', 'resistance_level']
            if not all(col in df.columns for col in required_cols):
                return None, f"Missing required columns. Expected: {required_cols}"
            return df, "OK"
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def load_data_report():
        """Load data report metrics"""
        filepath = Path("data/data_report.csv")
        if not filepath.exists():
            return None, f"File not found: {filepath}"
        try:
            df = pd.read_csv(filepath)
            required_cols = ['metric', 'value']
            if not all(col in df.columns for col in required_cols):
                return None, f"Missing required columns. Expected: {required_cols}"
            return df, "OK"
        except Exception as e:
            return None, str(e)

def check_dashboard_sections():
    """Check status of all dashboard sections"""
    sections = {
        "Tumor Growth Curves": DashboardDataLoader.load_tumor_growth(),
        "Treatment Comparison": DashboardDataLoader.load_treatment_comparison(),
        "Mutation & Resistance": DashboardDataLoader.load_mutation_resistance(),
        "Data Report": DashboardDataLoader.load_data_report()
    }
    
    status = {}
    for name, (data, msg) in sections.items():
        status[name] = {
            "loaded": data is not None,
            "message": msg,
            "records": len(data) if data is not None else 0
        }
    
    return status

def print_dashboard_status():
    """Print dashboard section status to console"""
    print("\n" + "="*70)
    print("DASHBOARD SECTION STATUS".center(70))
    print("="*70)
    
    status = check_dashboard_sections()
    for section, info in status.items():
        status_symbol = "✅" if info['loaded'] else "❌"
        print(f"{status_symbol} {section:<30} {info['message']:<30} ({info['records']} records)")
    
    print("="*70 + "\n")

if __name__ == '__main__':
    print_dashboard_status()
