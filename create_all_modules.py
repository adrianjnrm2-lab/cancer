"""
Script to generate all necessary Python modules for the AI Cancer Simulator
"""

import os
from pathlib import Path

# Define all module contents
MODULES = {}

# Data generation module
MODULES['data/synthetic_data.py'] = '''
"""Synthetic Tumor Cell Data Generation Module"""
import numpy as np
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

class SyntheticDataGenerator:
    def __init__(self, config_path='config/settings.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.cell_config = self.config['cell_types']
        self.treatment_config = self.config['treatments']
        self.sim_config = self.config['simulation']
        np.random.seed(self.sim_config['random_seed'])
    
    def generate_growth_trajectory(self, initial_cells, days, cell_type, 
                                   treatment=None, dose_level='medium',
                                   oxygen=0.5, nutrients=0.6):
        config = self.cell_config[cell_type]
        growth_rate = config['growth_rate']
        death_rate = config['death_rate']
        mutation_rate = config['mutation_rate']
        
        oxygen_factor = 1.0 if oxygen > 0.3 else 0.5
        nutrient_factor = 1.0 if nutrients > 0.4 else 0.6
        
        time_points = int(days / self.sim_config['time_step'])
        trajectory = []
        
        cell_count = initial_cells
        mutations = 0
        
        for t in range(time_points):
            day = t * self.sim_config['time_step']
            effective_growth = growth_rate * oxygen_factor * nutrient_factor
            effective_death = death_rate
            
            if treatment and day > 5:
                treat_config = self.treatment_config[treatment]
                dose = treat_config['doses'][dose_level]
                efficacy = treat_config['base_efficacy'] * (1 - config['drug_resistance'])
                kill_rate = efficacy * (dose / 50000) * 0.1
                effective_death += kill_rate
            
            net_growth = (effective_growth - effective_death) * cell_count
            noise = np.random.normal(0, 0.05 * abs(net_growth))
            cell_count += net_growth + noise
            cell_count = max(cell_count, 0)
            
            if np.random.random() < mutation_rate * cell_count / 10000:
                mutations += 1
            
            trajectory.append({
                'day': day, 'cell_count': cell_count, 'cell_type': cell_type,
                'treatment': treatment if treatment else 'none', 'dose_level': dose_level,
                'oxygen': oxygen, 'nutrients': nutrients, 'mutations': mutations,
                'growth_rate': effective_growth, 'death_rate': effective_death
            })
        
        return pd.DataFrame(trajectory)
    
    def generate_dataset(self, n_trajectories=100, save_path='data/processed'):
        all_data = []
        print(f"Generating {n_trajectories} synthetic trajectories...")
        
        for i in range(n_trajectories):
            initial_cells = np.random.randint(500, 2000)
            days = np.random.randint(30, 90)
            cell_type = np.random.choice(list(self.cell_config.keys()))
            
            if np.random.random() < 0.7:
                treatment = np.random.choice(list(self.treatment_config.keys()))
                dose_level = np.random.choice(['low', 'medium', 'high'])
            else:
                treatment = None
                dose_level = 'medium'
            
            oxygen = np.random.uniform(0.2, 1.0)
            nutrients = np.random.uniform(0.3, 1.0)
            
            trajectory = self.generate_growth_trajectory(
                initial_cells, days, cell_type, treatment, dose_level, oxygen, nutrients
            )
            
            trajectory['trajectory_id'] = i
            all_data.append(trajectory)
            
            if (i + 1) % 20 == 0:
                print(f"  Generated {i + 1}/{n_trajectories} trajectories")
        
        dataset = pd.concat(all_data, ignore_index=True)
        save_dir = Path(save_path)
        save_dir.mkdir(parents=True, exist_ok=True)
        
        dataset.to_csv(save_dir / 'tumor_growth_data.csv', index=False)
        print(f"Dataset saved to {save_dir / 'tumor_growth_data.csv'}")
        print(f"Total records: {len(dataset)}")
        
        return dataset

if __name__ == '__main__':
    generator = SyntheticDataGenerator()
    dataset = generator.generate_dataset(n_trajectories=200)
'''

# Create all modules
for module_path, content in MODULES.items():
    full_path = Path(module_path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, 'w') as f:
        f.write(content)
    print(f"Created: {module_path}")

print("\nAll modules created successfully!")
