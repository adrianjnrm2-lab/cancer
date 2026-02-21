"""Visualization Module"""
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

def create_3d_tumor(structure):
    """Create 3D tumor visualization"""
    size = structure.shape[0]
    x, y, z = np.where(structure > 0)
    colors = structure[x, y, z]
    
    color_map = {1: '#9370DB', 2: '#FF8C69', 3: '#90EE90'}
    marker_colors = [color_map.get(c, '#CCCCCC') for c in colors]
    
    fig = go.Figure(data=[go.Scatter3d(
        x=x, y=y, z=z, mode='markers',
        marker=dict(size=3, color=marker_colors, opacity=0.8)
    )])
    
    fig.update_layout(
        scene=dict(xaxis_title='X', yaxis_title='Y', zaxis_title='Z'),
        title='3D Tumor Structure', height=500
    )
    return fig

def create_growth_curve(history):
    """Create tumor growth curve"""
    import pandas as pd
    df = pd.DataFrame(history)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['time'], y=df['total_cells'],
                             mode='lines', name='Total Cells',
                             line=dict(color='#FF6B6B', width=3)))
    
    fig.update_layout(
        title='Tumor Growth Over Time',
        xaxis_title='Time (days)',
        yaxis_title='Tumor Cell Count',
        height=400
    )
    return fig

def create_treatment_heatmap(treatment_data):
    """Create treatment response heatmap"""
    fig = go.Figure(data=go.Heatmap(
        z=treatment_data,
        colorscale='RdYlGn_r',
        showscale=True
    ))
    
    fig.update_layout(
        title='Treatment Response Heatmap',
        xaxis_title='Targeted Therapy Dose',
        yaxis_title='Chemotherapy Dose',
        height=400
    )
    return fig
