# Quick Reference Guide

## Command Line Interface

### Main Commands

```bash
# Launch web interface
python main.py --mode interface --port 8050

# Run simulation
python main.py --mode simulate

# Generate data
python main.py --mode generate-data

# Train models
python main.py --mode train
```

## Configuration (config/settings.json)

### Cell Types

- **stem_like**: Slow-growing, highly resistant, core regions
- **drug_resistant**: Evolved resistance, scattered distribution
- **proliferative**: Fast-growing, outer regions, treatment-sensitive

### Treatments

- **none**: Natural growth only
- **chemotherapy**: Broad-spectrum, moderate efficacy
- **targeted_therapy**: Specific targets, high efficacy
- **combination**: Synergistic effects, best overall

### Dose Levels

- **low**: Minimal side effects, slower response
- **medium**: Balanced efficacy and toxicity
- **high**: Maximum efficacy, increased toxicity

## Interface Quick Guide

### Left Panel: Controls
1. Set initial cell count (500-2000)
2. Select cell types to include
3. Choose treatment type
4. Select dose level
5. Set simulation duration (30-90 days)
6. Click "Run Simulation"

### Center Panel: Main Visualizations
- **Growth Chart**: Track tumor size over time
- **Microenvironment**: Monitor oxygen and nutrients
- **AI Model**: View prediction accuracy
- **Heatmap**: Analyze treatment responses

### Right Panel: 3D & Results
- **3D Tumor**: Rotate and explore tumor structure
- **Animation**: Play/pause growth animation
- **Results**: Compare initial vs final states

## Key Metrics

- **Total Cells**: Overall tumor size
- **Growth Ratio**: Final/Initial size
- **Cell Composition**: % of each cell type
- **Mutations**: Total mutation events
- **Treatment Efficacy**: Reduction percentage
- **AI Accuracy**: Prediction accuracy %

## Typical Workflows

### 1. Compare Treatments
- Run simulation with 'none'
- Run with 'chemotherapy'
- Run with 'targeted_therapy'
- Run with 'combination'
- Compare results

### 2. Dose Optimization
- Fix treatment type
- Run with 'low' dose
- Run with 'medium' dose
- Run with 'high' dose
- Find optimal balance

### 3. Cell Type Study
- Enable only 'stem_like'
- Enable only 'drug_resistant'
- Enable only 'proliferative'
- Enable all types
- Compare dynamics

## Tips & Tricks

1. **Faster simulations**: Use 30-day duration
2. **Detailed analysis**: Use 90-day duration
3. **Clean comparison**: Use same initial conditions
4. **Realistic scenario**: Enable all cell types
5. **Extreme cases**: Test with 2000 initial cells

## Parameters at a Glance

| Parameter | Range | Default | Effect |
|-----------|-------|---------|--------|
| Initial Cells | 500-2000 | 1000 | Tumor size |
| Duration | 30-90 days | 50 | Simulation length |
| Oxygen | 0-100% | 50% | Growth rate |
| Nutrients | 0-100% | 60% | Carrying capacity |

## Common Observations

- **No treatment**: Exponential growth, then plateau
- **Chemotherapy**: Initial reduction, possible regrowth
- **Targeted therapy**: Strong early response, resistance
- **Combination**: Best sustained reduction

## AI Model Insights

- **RNN Accuracy**: 87% (growth prediction)
- **RL Agent**: Optimizes treatment sequences
- **Feature Importance**:
  - Drug dose: 42%
  - Cell mix: 31%
  - Microenvironment: 18%
  - Mutations: 9%

## File Locations

- **Config**: `config/settings.json`
- **Data**: `data/processed/tumor_growth_data.csv`
- **Models**: `models/saved_models/`
- **Logs**: Console output

## Performance Notes

- 3D rendering: ~1 second
- Simulation (50 days): ~2-5 seconds
- Data generation (200 trajectories): ~30 seconds
- Model training: ~2-5 minutes

## Need Help?

1. Check README.md for detailed docs
2. Review INSTALL.md for setup issues
3. Inspect config/settings.json for parameters
4. Run with --help flag for CLI options

```bash
python main.py --help
```
