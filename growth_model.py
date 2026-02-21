"""Tumor Growth Model Module"""
import numpy as np
import json
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class CellPopulation:
    cell_type: str
    count: int
    mutations: int = 0
    drug_resistance_level: float = 0.0
    
    def __post_init__(self):
        self.count = max(0, int(self.count))

class TumorGrowthModel:
    def __init__(self, config_path='config/settings.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.cell_config = self.config['cell_types']
        self.env_config = self.config['microenvironment']
        self.sim_config = self.config['simulation']
        self.populations: Dict[str, CellPopulation] = {}
        self.time = 0.0
        self.history = []
        self.oxygen_level = 0.5
        self.nutrient_level = 0.6
        self.ph_level = 7.0
    
    def initialize_populations(self, initial_counts: Dict[str, int]):
        self.populations = {}
        for cell_type, count in initial_counts.items():
            if cell_type in self.cell_config:
                self.populations[cell_type] = CellPopulation(
                    cell_type=cell_type, count=count,
                    drug_resistance_level=self.cell_config[cell_type]['drug_resistance']
                )
        self.time = 0.0
        self.history = []
        self._record_state()
    
    def _get_total_population(self) -> int:
        return sum(pop.count for pop in self.populations.values())
    
    def _update_microenvironment(self):
        total_cells = self._get_total_population()
        if total_cells > 50000:
            self.oxygen_level = max(0.1, 0.8 - (total_cells - 50000) / 100000)
        else:
            self.oxygen_level = min(0.9, 0.5 + total_cells / 200000)
        
        if total_cells > 40000:
            self.nutrient_level = max(0.2, 0.9 - (total_cells - 40000) / 80000)
        else:
            self.nutrient_level = min(0.95, 0.6 + total_cells / 150000)
        
        self.ph_level = 7.4 - 0.4 * (total_cells / 100000)
        self.ph_level = np.clip(self.ph_level, 6.5, 7.5)
    
    def step(self, dt: float, treatment_effect: Dict[str, float] = None) -> Dict[str, int]:
        self.time += dt
        self._update_microenvironment()
        
        K = int(200000 * (0.5 + 0.5 * self.oxygen_level) * (0.5 + 0.5 * self.nutrient_level))
        N_total = self._get_total_population()
        
        new_populations = {}
        for cell_type, population in self.populations.items():
            config = self.cell_config[cell_type]
            base_growth = config['growth_rate']
            base_death = config['death_rate']
            mutation_rate = config['mutation_rate']
            
            oxygen_factor = 1.0 if self.oxygen_level > 0.3 else (0.3 + 0.7 * self.oxygen_level / 0.3)
            nutrient_factor = 1.0 if self.nutrient_level > 0.4 else (0.4 + 0.6 * self.nutrient_level / 0.4)
            crowding_factor = max(0, 1 - N_total / K)
            
            growth_rate = base_growth * oxygen_factor * nutrient_factor * crowding_factor
            death_rate = base_death
            
            if treatment_effect and cell_type in treatment_effect:
                resistance = population.drug_resistance_level
                effective_treatment = treatment_effect[cell_type] * (1 - resistance)
                death_rate += effective_treatment
            
            dN = (growth_rate - death_rate) * population.count * dt
            if population.count > 0:
                noise = np.random.normal(0, 0.03 * abs(dN))
                dN += noise
            
            new_count = max(0, int(population.count + dN))
            
            mutation_events = 0
            if new_count > 0:
                mutation_prob = mutation_rate * new_count * dt / 100
                if np.random.random() < mutation_prob:
                    mutation_events = 1
                    population.drug_resistance_level = min(
                        0.95, population.drug_resistance_level + np.random.uniform(0.01, 0.05)
                    )
            
            new_populations[cell_type] = CellPopulation(
                cell_type=cell_type, count=new_count, mutations=population.mutations + mutation_events,
                drug_resistance_level=population.drug_resistance_level
            )
        
        self.populations = new_populations
        self._record_state()
        return {ct: pop.count for ct, pop in self.populations.items()}
    
    def _record_state(self):
        state = {
            'time': self.time, 'total_cells': self._get_total_population(),
            'oxygen': self.oxygen_level, 'nutrients': self.nutrient_level, 'ph': self.ph_level
        }
        for cell_type, population in self.populations.items():
            state[f'{cell_type}_count'] = population.count
            state[f'{cell_type}_mutations'] = population.mutations
            state[f'{cell_type}_resistance'] = population.drug_resistance_level
        self.history.append(state)
    
    def get_state(self) -> Dict:
        return self.history[-1] if self.history else {}
    
    def get_history(self) -> List[Dict]:
        return self.history
