"""
AI Data Pipeline Module
Loads, processes, and prepares data for ML models
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
from sklearn.impute import SimpleImputer
import warnings
warnings.filterwarnings('ignore')

class AIDataPipeline:
    """Load and preprocess all available data"""
    
    def __init__(self, data_dir='data', recursive=True, verified_only=False, quality_levels=('high',), provenance_path='config/data_provenance.json'):
        self.data_dir = Path(data_dir)
        self.recursive = recursive
        self.verified_only = verified_only
        self.quality_levels = tuple(quality_levels) if quality_levels else tuple()
        self.provenance_path = Path(provenance_path)
        self.raw_data = {}
        self.processed_data = None
        self.column_mapping = {}
        self.scalers = {}
        self.encoders = {}

    def _get_verified_keywords(self):
        """Get dataset keywords from provenance filtered by quality level."""
        if not self.verified_only or not self.provenance_path.exists():
            return []
        try:
            with open(self.provenance_path, 'r', encoding='utf-8') as f:
                provenance = json.load(f)
        except Exception:
            return []

        keywords = []
        for src in provenance.get('data_sources', []):
            quality = str(src.get('data_quality', '')).lower()
            if quality not in self.quality_levels:
                continue
            name = str(src.get('name', '')).lower()
            for token in ('tcga', 'metabric', 'ccle', 'seer'):
                if token in name:
                    keywords.append(token)
        return sorted(set(keywords))
        
    def load_all_data(self):
        """Load all CSV/TSV files from data directory"""
        print("\n" + "="*70)
        print("LOADING DATA FROM", self.data_dir)
        print("="*70)
        
        if self.recursive:
            csv_files = list(self.data_dir.rglob('*.csv')) + list(self.data_dir.rglob('*.tsv'))
        else:
            csv_files = list(self.data_dir.glob('*.csv')) + list(self.data_dir.glob('*.tsv'))
        verified_keywords = self._get_verified_keywords()
        if self.verified_only:
            print(f"Verified-only mode ON. Quality levels: {self.quality_levels}")
            if verified_keywords:
                print(f"Verified dataset filters: {', '.join(verified_keywords)}")
            else:
                print("No verified filters found; loading all discovered files.")
        
        for file_path in csv_files:
            if file_path.name.startswith('.'):
                continue
            try:
                if self.verified_only and verified_keywords:
                    file_id = file_path.stem.lower()
                    if not any(k in file_id for k in verified_keywords):
                        continue
                df = pd.read_csv(file_path)
                dataset_key = str(file_path.relative_to(self.data_dir)).replace('\\', '/')
                self.raw_data[dataset_key] = df
                print(f"✓ Loaded {file_path.name}: {df.shape[0]} rows × {df.shape[1]} columns")
            except Exception as e:
                print(f"✗ Error loading {file_path.name}: {str(e)}")
        
        return self.raw_data
    
    def detect_and_map_columns(self):
        """Auto-detect columns and map to standard fields"""
        print("\n" + "-"*70)
        print("COLUMN MAPPING")
        print("-"*70)
        
        standard_fields = {
            'tumor_size': ['tumor_size', 'tumor_size_cm', 'size', 'tumor_cells', 'total_cells'],
            'time': ['time', 'day', 'days', 'date'],
            'age': ['age', 'age_at_diagnosis', 'age_at_dx'],
            'cancer_type': ['cancer_type', 'cancer_site', 'tissue_origin', 'type'],
            'treatment_type': ['treatment', 'treatment_type', 'therapy', 'therapy_type'],
            'survival_months': ['survival', 'survival_months', 'overall_survival_months'],
            'gene_mutation': ['mutation', 'mutation_count', 'mutation_burden', 'egfr_mutation', 'kras_mutation'],
            'resistance_status': ['resistance', 'resistance_level', 'drug_resistant', 'er_status']
        }
        
        combined_data = []
        
        for dataset_name, df in self.raw_data.items():
            cols = df.columns.str.lower()
            mapping = {}
            
            for standard_field, possible_names in standard_fields.items():
                for possible_name in possible_names:
                    if any(possible_name in col for col in cols):
                        original_col = df.columns[df.columns.str.lower().str.contains(possible_name)][0]
                        mapping[standard_field] = original_col
                        break
            
            # Map columns if found
            df_mapped = pd.DataFrame()
            for field, original_col in mapping.items():
                if original_col in df.columns:
                    df_mapped[field] = df[original_col]
            
            if not df_mapped.empty:
                df_mapped['dataset_source'] = dataset_name
                combined_data.append(df_mapped)
                print(f"  {dataset_name}: {len(df_mapped.columns)-1} fields mapped")
        
        if combined_data:
            self.processed_data = pd.concat(combined_data, ignore_index=True, sort=False)
            return self.processed_data
        
        return None
    
    def clean_data(self):
        """Fill missing values and clean data"""
        print("\n" + "-"*70)
        print("DATA CLEANING")
        print("-"*70)
        
        if self.processed_data is None:
            return None
        
        df = self.processed_data.copy()
        
        # Numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            mean_val = df[col].mean()
            df[col].fillna(mean_val, inplace=True)
            print(f"  Filled {col} (numeric) with mean: {mean_val:.2f}")
        
        # Categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if col != 'dataset_source':
                mode_val = df[col].mode()[0] if len(df[col].mode()) > 0 else 'Unknown'
                df[col].fillna(mode_val, inplace=True)
                print(f"  Filled {col} (categorical) with mode: {mode_val}")
        
        print(f"✓ Cleaned data: {df.shape[0]} rows × {df.shape[1]} columns")
        self.processed_data = df
        return df
    
    def normalize_data(self):
        """Normalize numeric features"""
        print("\n" + "-"*70)
        print("NORMALIZATION")
        print("-"*70)
        
        df = self.processed_data.copy()
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        scaler = StandardScaler()
        df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
        
        self.scalers['global'] = scaler
        print(f"✓ Normalized {len(numeric_cols)} numeric features")
        
        self.processed_data = df
        return df
    
    def encode_categorical(self):
        """Encode categorical features"""
        print("\n" + "-"*70)
        print("CATEGORICAL ENCODING")
        print("-"*70)
        
        df = self.processed_data.copy()
        
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if col != 'dataset_source':
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.encoders[col] = le
                print(f"✓ Encoded {col}: {len(le.classes_)} unique values")
        
        self.processed_data = df
        return df
    
    def get_processed_data(self):
        """Get final processed data"""
        if self.processed_data is None:
            self.load_all_data()
            self.detect_and_map_columns()
            self.clean_data()
            self.normalize_data()
            self.encode_categorical()
        
        return self.processed_data
    
    def get_raw_data(self):
        """Get raw combined data (before scaling)"""
        df = self.processed_data.copy()
        # Reverse normalize
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = self.scalers['global'].inverse_transform(df[numeric_cols])
        return df


def main():
    """Test data pipeline"""
    pipeline = AIDataPipeline()
    
    # Load and process
    pipeline.load_all_data()
    pipeline.detect_and_map_columns()
    pipeline.clean_data()
    pipeline.normalize_data()
    pipeline.encode_categorical()
    
    # Display results
    df = pipeline.get_processed_data()
    print("\n" + "="*70)
    print("FINAL PROCESSED DATA")
    print("="*70)
    print(f"Shape: {df.shape}")
    print(f"\nColumns: {list(df.columns)}")
    print(f"\nFirst few rows:")
    print(df.head())
    
    return pipeline


if __name__ == '__main__':
    main()
