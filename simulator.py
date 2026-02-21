"""Main Simulation Engine"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from growth_model import TumorGrowthModel
from treatment import TreatmentModel
import json

class TumorSimulator:
    def __init__(self, config_path='config/settings.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.sim_config = self.config['simulation']
        self.growth_model = TumorGrowthModel(config_path)
        self.treatment_model = TreatmentModel(config_path)
        self.is_running = False
        self.current_time = 0.0
    
    def setup(self, initial_populations, oxygen_level=0.5, nutrient_level=0.6):
        self.growth_model.initialize_populations(initial_populations)
        self.growth_model.oxygen_level = oxygen_level
        self.growth_model.nutrient_level = nutrient_level
        self.current_time = 0.0
    
    def run(self, duration_days, treatment_type=None, dose_level='medium', treatment_start_day=5.0):
        self.is_running = True
        
        if treatment_type and treatment_type != 'none':
            self.treatment_model.start_treatment(treatment_type, dose_level, start_time=treatment_start_day)
        
        dt = self.sim_config['time_step']
        num_steps = int(duration_days / dt)
        
        for step in range(num_steps):
            self.current_time = step * dt
            populations = {ct: pop.count for ct, pop in self.growth_model.populations.items()}
            treatment_effects = self.treatment_model.calculate_treatment_effect(self.current_time, populations, dt)
            self.growth_model.step(dt, treatment_effects)
        
        self.is_running = False
        return self.growth_model.get_history()
    
    def get_history(self):
        return self.growth_model.get_history()
