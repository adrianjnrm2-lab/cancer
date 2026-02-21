# Installation Guide

## System Requirements

- Python 3.8 or higher
- 4GB RAM minimum (8GB recommended)
- Modern web browser (Chrome, Firefox, Safari, Edge)
- 500MB free disk space

## Installation Steps

### 1. Navigate to Project Directory

```bash
cd AI_Cancer_Simulator
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- NumPy, Pandas (data processing)
- Matplotlib, Seaborn, Plotly (visualization)
- Scikit-learn (machine learning)
- PyTorch (deep learning)
- Dash (web interface)
- And other required packages

### 4. Verify Installation

```bash
python -c "import numpy, pandas, plotly, dash; print('All dependencies installed successfully!')"
```

## Quick Start Commands

### Launch Web Interface

```bash
python main.py --mode interface
```

Then open: `http://localhost:8050`

### Generate Training Data

```bash
python main.py --mode generate-data
```

### Run Example Simulation

```bash
python main.py --mode simulate
```

### Train AI Models

```bash
python main.py --mode train
```

## Troubleshooting

### Issue: pip install fails

**Solution 1**: Upgrade pip
```bash
python -m pip install --upgrade pip
```

**Solution 2**: Install packages individually
```bash
pip install numpy pandas matplotlib
pip install plotly dash dash-bootstrap-components
pip install scikit-learn torch
```

### Issue: Port 8050 already in use

**Solution**: Use different port
```bash
python main.py --mode interface --port 8051
```

### Issue: Import errors

**Solution**: Ensure you're in the correct directory
```bash
cd AI_Cancer_Simulator
python main.py
```

### Issue: Slow performance

**Solution**: Reduce visualization resolution in `config/settings.json`:
```json
"visualization": {
  "tumor_3d_resolution": 30
}
```

## Platform-Specific Notes

### Windows
- Use `python` instead of `python3`
- Backslashes in paths: `venv\Scripts\activate`

### macOS
- May need to install Xcode Command Line Tools
- Use `python3` explicitly

### Linux
- May need `python3-dev` package
- Use `python3` and `pip3`

## Next Steps

After installation:
1. Read the README.md for full documentation
2. Explore the web interface
3. Try running example simulations
4. Customize parameters in config/settings.json
5. Generate training data and train AI models

## Support

For issues:
- Check Troubleshooting section above
- Review README.md
- Check GitHub Issues

Happy Simulating!
