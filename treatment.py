"""Treatment Module"""
import numpy as np
import json
from typing import Dict

class TreatmentModel:
    def __init__(self, config_path='config/settings.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.treatment_config = self.config['treatments']
        self.cell_config = self.config['cell_types']
        self.active_treatment = None
        self.dose_level = None
        self.treatment_start_time = None
        self.cumulative_dose = 0.0
    
    def start_treatment(self, treatment_type: str, dose_level: str, start_time: float = 0.0):
        self.active_treatment = treatment_type
        self.dose_level = dose_level
        self.treatment_start_time = start_time
        self.cumulative_dose = 0.0
    
    def calculate_treatment_effect(self, current_time: float, cell_populations: Dict[str, int], dt: float) -> Dict[str, float]:
        if not self.active_treatment or current_time < self.treatment_start_time:
            return {cell_type: 0.0 for cell_type in cell_populations.keys()}
        
        if self.active_treatment not in self.treatment_config:
            return {cell_type: 0.0 for cell_type in cell_populations.keys()}
        
        treatment = self.treatment_config[self.active_treatment]
        dose_levels = {
            'low': treatment.get('low_dose', 5000),
            'medium': treatment.get('medium_dose', 25000),
            'high': treatment.get('high_dose', 50000)
        }
        dose = dose_levels.get(self.dose_level, 25000)
        base_efficacy = treatment.get('effectiveness', 0.5)
        self.cumulative_dose += dose * dt / 10.0
        
        death_rates = {}
        time_on_treatment = current_time - self.treatment_start_time
        
        for cell_type in cell_populations.keys():
            if cell_type not in self.cell_config:
                death_rates[cell_type] = 0.0
                continue
            
            resistance = self.cell_config[cell_type]['drug_resistance']
            
            # Generic treatment effect calculation based on drug type
            if self.active_treatment == 'none':
                kill_rate = 0.0
            elif self.active_treatment == 'chemotherapy':
                # Chemotherapy is non-selective, higher toxicity
                kill_rate = base_efficacy * (1 - resistance * 0.7) * (dose / 30000)
            elif self.active_treatment == 'targeted_therapy':
                # Targeted more effective on proliferative, less on resistant
                if cell_type == 'proliferative':
                    kill_rate = base_efficacy * 1.5 * (1 - resistance * 0.5) * (dose / 48000)
                else:
                    kill_rate = base_efficacy * 0.6 * (1 - resistance * 0.7) * (dose / 48000)
            elif self.active_treatment == 'combination_therapy':
                # Combination therapy very effective but with high toxicity
                if cell_type == 'stem_like':
                    kill_rate = base_efficacy * 1.2 * (1 - resistance * 0.6) * (dose / 40000)
                elif cell_type == 'drug_resistant':
                    kill_rate = base_efficacy * 0.9 * (1 - resistance * 0.8) * (dose / 40000)
                else:
                    kill_rate = base_efficacy * 1.4 * (1 - resistance * 0.5) * (dose / 40000)
            elif self.active_treatment == 'immunotherapy':
                # Immunotherapy more effective on non-stem cells
                if cell_type == 'stem_like':
                    kill_rate = base_efficacy * 0.6 * (1 - resistance * 0.8) * (dose / 35000)
                else:
                    kill_rate = base_efficacy * 1.3 * (1 - resistance * 0.4) * (dose / 35000)
            elif self.active_treatment == 'hormonal_therapy':
                # Hormonal therapy - slow acting but selective
                kill_rate = base_efficacy * (1 - resistance * 0.6) * (dose / 28000) * 0.8
            elif self.active_treatment == 'radiation_therapy':
                # Radiation - non-selective, cumulative effect
                kill_rate = base_efficacy * (1 - resistance * 0.5) * (dose / 8000) * (1 + time_on_treatment / 100)
            elif self.active_treatment == 'checkpoint_inhibitor':
                # Checkpoint inhibitors - immune-mediated, selective
                if cell_type != 'proliferative':
                    kill_rate = base_efficacy * 1.1 * (1 - resistance * 0.3) * (dose / 40000)
                else:
                    kill_rate = base_efficacy * 1.4 * (1 - resistance * 0.2) * (dose / 40000)
            elif self.active_treatment == 'tyrosine_kinase_inhibitor':
                # TKI - targeted against specific pathways
                if cell_type == 'proliferative':
                    kill_rate = base_efficacy * 1.6 * (1 - resistance * 0.4) * (dose / 30000)
                else:
                    kill_rate = base_efficacy * 0.7 * (1 - resistance * 0.6) * (dose / 30000)
            elif self.active_treatment == 'monoclonal_antibody':
                # Monoclonal antibody - selective and targeted
                kill_rate = base_efficacy * 1.2 * (1 - resistance * 0.5) * (dose / 50000)
            elif self.active_treatment == 'gene_therapy':
                # Gene therapy - high efficacy but limited resistance
                kill_rate = base_efficacy * 1.5 * (1 - resistance * 0.2) * (dose / 60000)
            else:
                kill_rate = 0.0
            
            # Apply dose-response curve
            kill_rate = kill_rate * (1 - np.exp(-dose / 20000))
            
            # Resistance evolution over time
            if time_on_treatment > 20:
                resistance_factor = max(0.5, 1.0 - 0.3 * (time_on_treatment - 20) / 50)
                kill_rate *= resistance_factor
            
            death_rates[cell_type] = max(0.0, kill_rate)
        
        return death_rates
