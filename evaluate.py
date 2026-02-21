"""Evaluation Module"""
import numpy as np

def calculate_metrics(history):
    if not history:
        return {}
    
    initial = history[0]
    final = history[-1]
    
    return {
        'initial_cells': initial['total_cells'],
        'final_cells': final['total_cells'],
        'growth_ratio': final['total_cells'] / max(initial['total_cells'], 1),
        'duration': final['time']
    }
