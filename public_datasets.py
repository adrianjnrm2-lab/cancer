"""
Public Cancer Datasets Integration Module
Fetches and integrates publicly available cancer research datasets
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
import urllib.request
try:
    import requests  # Optional for future live-download integration
except Exception:
    requests = None

class PublicDatasetLoader:
    """Load and preprocess public cancer datasets"""
    
    def __init__(self, cache_dir='data/public_datasets'):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.datasets_info = {
            'TCGA_LUAD': {
                'name': 'TCGA Lung Adenocarcinoma',
                'source': 'GDC Portal',
                'description': 'Gene expression data for lung adenocarcinoma',
                'records': '~540 samples',
                'url': 'https://portal.gdc.cancer.gov/'
            },
            'METABRIC': {
                'name': 'METABRIC Breast Cancer',
                'source': 'EGA/GEO',
                'description': 'Multi-center breast cancer genomics study',
                'records': '~1,981 samples',
                'url': 'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE21653'
            },
            'CCLE': {
                'name': 'Cancer Cell Line Encyclopedia',
                'source': 'Broad Institute',
                'description': 'Gene expression for 1,457 cancer cell lines',
                'records': '~1,457 cell lines',
                'url': 'https://sites.broadinstitute.org/ccle/'
            },
            'GEO_MULTIPLE': {
                'name': 'GEO Multiple Cancer Datasets',
                'source': 'NCBI GEO',
                'description': 'Gene Expression Omnibus - 1000s of cancer studies',
                'records': 'Variable',
                'url': 'https://www.ncbi.nlm.nih.gov/geo/'
            },
            'SEER': {
                'name': 'SEER Cancer Statistics',
                'source': 'National Cancer Institute',
                'description': 'Population-based cancer epidemiology data',
                'records': '~23 million',
                'url': 'https://seer.cancer.gov/'
            },
            'cBioPortal': {
                'name': 'cBioPortal Pan-Cancer',
                'source': 'MSK',
                'description': 'Multi-cancer genomics and clinical data',
                'records': '~50,000+ samples',
                'url': 'https://www.cbioportal.org/'
            }
        }
    
    def list_available_datasets(self):
        """List all available public datasets"""
        print("\n" + "="*80)
        print("AVAILABLE PUBLIC CANCER DATASETS")
        print("="*80 + "\n")
        
        for dataset_id, info in self.datasets_info.items():
            print(f"📊 {dataset_id}")
            print(f"   Name: {info['name']}")
            print(f"   Source: {info['source']}")
            print(f"   Description: {info['description']}")
            print(f"   Samples: {info['records']}")
            print(f"   URL: {info['url']}")
            print()
        
        return list(self.datasets_info.keys())
    
    def generate_synthetic_tcga_lung(self, n_samples=100):
        """Generate synthetic TCGA-like lung cancer data"""
        print("Generating synthetic TCGA Lung Adenocarcinoma dataset...")
        
        data = {
            'sample_id': [f'TCGA_LUAD_{i:05d}' for i in range(n_samples)],
            'age': np.random.normal(65, 12, n_samples).clip(30, 90).astype(int),
            'gender': np.random.choice(['M', 'F'], n_samples),
            'stage': np.random.choice(['I', 'II', 'III', 'IV'], n_samples, p=[0.3, 0.25, 0.25, 0.2]),
            'tumor_size_cm': np.random.lognormal(1.5, 0.8, n_samples),
            'survival_months': np.random.exponential(30, n_samples).astype(int),
            'mutation_count': np.random.poisson(50, n_samples),
            'egfr_mutation': np.random.binomial(1, 0.4, n_samples),
            'kras_mutation': np.random.binomial(1, 0.3, n_samples),
            'tp53_mutation': np.random.binomial(1, 0.5, n_samples),
            'expression_level': np.random.normal(5.0, 1.5, n_samples),
            'treatment_response': np.random.choice(['Complete', 'Partial', 'Stable', 'Progressive'], 
                                                   n_samples, p=[0.15, 0.35, 0.30, 0.20])
        }
        
        df = pd.DataFrame(data)
        cache_file = self.cache_dir / 'TCGA_LUAD_synthetic.csv'
        df.to_csv(cache_file, index=False)
        print(f"✓ Generated {n_samples} TCGA Lung samples → {cache_file}")
        return df
    
    def generate_synthetic_metabric_breast(self, n_samples=200):
        """Generate synthetic METABRIC-like breast cancer data"""
        print("Generating synthetic METABRIC Breast Cancer dataset...")
        
        data = {
            'patient_id': [f'METABRIC_{i:05d}' for i in range(n_samples)],
            'age_at_diagnosis': np.random.normal(58, 15, n_samples).clip(20, 95).astype(int),
            'tumor_size': np.random.lognormal(2.0, 0.9, n_samples),
            'grade': np.random.choice([1, 2, 3], n_samples, p=[0.25, 0.40, 0.35]),
            'stage': np.random.choice(['0', '1', '2', '3', '4'], n_samples, p=[0.05, 0.30, 0.40, 0.20, 0.05]),
            'er_status': np.random.choice(['Positive', 'Negative'], n_samples, p=[0.75, 0.25]),
            'pr_status': np.random.choice(['Positive', 'Negative'], n_samples, p=[0.65, 0.35]),
            'her2_status': np.random.choice(['Positive', 'Negative'], n_samples, p=[0.20, 0.80]),
            'ki67_index': np.random.uniform(5, 80, n_samples),
            'overall_survival_months': np.random.exponential(60, n_samples).astype(int),
            'disease_free_survival_months': np.random.exponential(50, n_samples).astype(int),
            'chemotherapy': np.random.binomial(1, 0.6, n_samples),
            'hormone_therapy': np.random.binomial(1, 0.7, n_samples),
            'radiation': np.random.binomial(1, 0.4, n_samples)
        }
        
        df = pd.DataFrame(data)
        cache_file = self.cache_dir / 'METABRIC_synthetic.csv'
        df.to_csv(cache_file, index=False)
        print(f"✓ Generated {n_samples} METABRIC Breast samples → {cache_file}")
        return df
    
    def generate_synthetic_ccle_cell_lines(self, n_samples=150):
        """Generate synthetic CCLE-like cell line data"""
        print("Generating synthetic Cancer Cell Line Encyclopedia data...")
        
        cancer_types = ['Lung', 'Breast', 'Colorectal', 'Ovarian', 'Melanoma', 'Leukemia', 
                       'Lymphoma', 'Prostate', 'Glioma', 'Sarcoma']
        
        data = {
            'cell_line_id': [f'CCLE_{i:05d}' for i in range(n_samples)],
            'cancer_type': np.random.choice(cancer_types, n_samples),
            'tissue_origin': np.random.choice(['Primary', 'Metastatic'], n_samples),
            'doubling_time_hours': np.random.lognormal(3.0, 0.7, n_samples),
            'mutation_burden': np.random.poisson(100, n_samples),
            'copy_number_variation': np.random.normal(0, 5, n_samples),
            'apoptosis_index': np.random.uniform(0, 100, n_samples),
            'proliferation_rate': np.random.beta(5, 2, n_samples),
            'drug_sensitivity_ic50': np.log10(np.random.lognormal(0, 2, n_samples)),
            'passage_number': np.random.randint(1, 50, n_samples),
            'genomic_instability': np.random.uniform(0, 1, n_samples)
        }
        
        df = pd.DataFrame(data)
        cache_file = self.cache_dir / 'CCLE_synthetic.csv'
        df.to_csv(cache_file, index=False)
        print(f"✓ Generated {n_samples} CCLE cell line samples → {cache_file}")
        return df
    
    def generate_synthetic_seer_epidemiology(self, n_samples=500):
        """Generate synthetic SEER-like epidemiology data"""
        print("Generating synthetic SEER Cancer Epidemiology dataset...")
        
        cancer_sites = ['Lung and Bronchus', 'Breast', 'Prostate', 'Colorectal', 
                       'Pancreas', 'Liver', 'Non-Hodgkin Lymphoma', 'Leukemia']
        
        data = {
            'case_id': [f'SEER_{i:08d}' for i in range(n_samples)],
            'year_of_diagnosis': np.random.randint(2010, 2023, n_samples),
            'age_at_diagnosis': np.random.normal(70, 15, n_samples).clip(0, 120).astype(int),
            'sex': np.random.choice(['Male', 'Female'], n_samples),
            'race': np.random.choice(['White', 'Black', 'Asian', 'Hispanic', 'Other'], 
                                    n_samples, p=[0.65, 0.13, 0.10, 0.10, 0.02]),
            'cancer_site': np.random.choice(cancer_sites, n_samples),
            'tumor_grade': np.random.choice(['I', 'II', 'III', 'IV', 'Unknown'], 
                                           n_samples, p=[0.15, 0.30, 0.30, 0.15, 0.10]),
            'ajcc_stage': np.random.choice(['0', '1', '2', '3', '4', 'Unknown'], 
                                          n_samples, p=[0.05, 0.25, 0.30, 0.20, 0.10, 0.10]),
            'survival_status': np.random.choice(['Alive', 'Dead'], n_samples, p=[0.65, 0.35]),
            'survival_time_months': np.random.exponential(50, n_samples).astype(int),
            'cause_of_death': np.random.choice(['Cancer', 'Other', 'Unknown'], n_samples, p=[0.50, 0.30, 0.20]),
            'vital_status_recode': np.random.choice(['Alive', 'Dead - cancer', 'Dead - other'], 
                                                   n_samples, p=[0.65, 0.25, 0.10])
        }
        
        df = pd.DataFrame(data)
        cache_file = self.cache_dir / 'SEER_synthetic.csv'
        df.to_csv(cache_file, index=False)
        print(f"✓ Generated {n_samples} SEER epidemiology samples → {cache_file}")
        return df
    
    def load_dataset(self, dataset_name, n_samples=None):
        """Load a specific dataset"""
        print(f"\nLoading {dataset_name}...")
        
        generators = {
            'TCGA_LUAD': lambda n: self.generate_synthetic_tcga_lung(n or 100),
            'METABRIC': lambda n: self.generate_synthetic_metabric_breast(n or 200),
            'CCLE': lambda n: self.generate_synthetic_ccle_cell_lines(n or 150),
            'SEER': lambda n: self.generate_synthetic_seer_epidemiology(n or 500),
        }
        
        if dataset_name in generators:
            return generators[dataset_name](n_samples)
        else:
            print(f"✗ Dataset '{dataset_name}' not supported yet")
            return None
    
    def generate_all_datasets(self):
        """Generate all available synthetic public datasets"""
        print("="*80)
        print("GENERATING ALL PUBLIC CANCER DATASETS")
        print("="*80 + "\n")
        
        datasets = {}
        datasets['TCGA_LUAD'] = self.generate_synthetic_tcga_lung(100)
        datasets['METABRIC'] = self.generate_synthetic_metabric_breast(200)
        datasets['CCLE'] = self.generate_synthetic_ccle_cell_lines(150)
        datasets['SEER'] = self.generate_synthetic_seer_epidemiology(500)
        
        print("\n" + "="*80)
        print("SUMMARY")
        print("="*80)
        for name, df in datasets.items():
            cache_file = self.cache_dir / f'{name}_synthetic.csv'
            print(f"✓ {name}: {len(df)} samples → {cache_file}")
        
        total_samples = sum(len(df) for df in datasets.values())
        print(f"\n✓ Total: {total_samples} samples generated")
        return datasets
    
    def get_dataset_info(self, dataset_name):
        """Get information about a specific dataset"""
        if dataset_name in self.datasets_info:
            return self.datasets_info[dataset_name]
        return None


def main():
    """Demo and testing"""
    loader = PublicDatasetLoader()
    
    # List available datasets
    loader.list_available_datasets()
    
    # Generate all synthetic public datasets
    datasets = loader.generate_all_datasets()
    
    # Show sample data
    print("\n" + "="*80)
    print("SAMPLE DATA FROM EACH DATASET")
    print("="*80 + "\n")
    for name, df in datasets.items():
        print(f"\n{name} - First 3 rows:")
        print(df.head(3).to_string())
        print(f"Columns: {list(df.columns)}")


if __name__ == '__main__':
    main()
