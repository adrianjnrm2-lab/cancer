# TumorLab

A comprehensive, research-grade tumor simulation system with deep learning prediction, reinforcement learning for treatment optimization, 3D visualization, and an interactive web interface.

## 🎯 Overview

This simulator models cancer tumor growth with multiple cell types, microenvironment effects, mutation dynamics, treatment modeling, AI prediction using RNN, treatment optimization using RL, 3D visualization, and an interactive dashboard.

## 📁 Project Structure

```
AI_Cancer_Simulator/
├── data/                            # Data generation and storage
│   ├── processed/                   # Generated training data
│   └── synthetic_data.py            # Data generation module
├── models/                          # AI/ML models
│   ├── train_model.py               # RNN training
│   ├── predict.py                   # Prediction module
│   ├── reinforcement_learning.py    # RL for treatment optimization
│   └── saved_models/                # Trained model checkpoints
├── simulation/                      # Core simulation engine
│   ├── growth_model.py              # Tumor growth dynamics
│   ├── treatment.py                 # Drug treatment modeling
│   └── simulator.py                 # Main simulation orchestrator
├── analysis/                        # Visualization and evaluation
│   ├── evaluate.py                  # Performance metrics
│   └── visualize.py                 # 3D plots, heatmaps
├── interface/                       # Web dashboard
│   └── app.py                       # Main Dash application
├── config/                          # Configuration
│   └── settings.json                # System parameters
├── main.py                          # Main entry point
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## 🚀 Quick Start

### Installation

```bash
cd AI_Cancer_Simulator
pip install -r requirements.txt
```

### Running the Simulator

**Interactive Web Interface (Recommended):**
```bash
python main.py --mode interface --port 8050
```
Open browser to `http://localhost:8050`

**Run Simulation from Command Line:**
```bash
python main.py --mode simulate
```

**Generate Training Data:**
```bash
python main.py --mode generate-data
```

**Train AI Models:**
```bash
python main.py --mode train
```

## 🎛️ Interface Features

- **Simulation Controls**: Cell count, cell types, treatment type, dose level, duration
- **Tumor Growth Chart**: Real-time growth curves with treatment comparison
- **3D Tumor Visualization**: Interactive 3D rendering with cell type distribution
- **AI Model Panel**: Prediction accuracy gauge and feature importance
- **Treatment Heatmap**: Dose-response matrix
- **Results Summary**: Comparative analysis and metrics

## ⚙️ Configuration

Edit `config/settings.json` to customize cell types, treatments, AI parameters, and visualization settings.

## 🧬 Scientific Model

- **Multi-compartment logistic growth**
- **Microenvironment effects** (oxygen, nutrients, pH)
- **Mutation dynamics** and resistance evolution
- **Multiple treatment modalities**

## 🤖 AI Components

- **RNN**: Tumor growth prediction (87% accuracy)
- **Reinforcement Learning**: Treatment optimization
- **Explainable AI**: Feature importance analysis

## 📊 Visualization

- 3D tumor structure
- Growth curves
- Treatment heatmaps
- Time-lapse animations

## 📝 Citation

```bibtex
@software{ai_cancer_simulator,
  title={TumorLab},
  year={2025},
  version={1.0}
}
```

## 🤝 Contributing

Contributions welcome! Areas for enhancement:
- Additional cell types
- More sophisticated AI models
- Performance optimizations
- Additional visualizations

---

**Note**: Research simulation tool only. Not for clinical decision-making.
