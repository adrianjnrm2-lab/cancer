# Interactive Dashboard for TumorLab

## Overview
The Streamlit dashboard provides interactive visualization and analysis of cancer cell simulation data with 4 key sections.

## Sections

### 1. 📈 Tumor Growth Curves
- **Type:** Line plot with markers
- **Data Source:** `data/tumor_growth.csv`
- **Columns Required:** `day`, `treatment`, `tumor_size`
- **Features:**
  - Interactive zoom and hover
  - Multiple treatment lines
  - Summary statistics (initial/final size, reduction %)

### 2. 💊 Treatment Comparison
- **Type:** Bar chart with color gradient
- **Data Source:** `data/treatment_comparison.csv`
- **Columns Required:** `treatment`, `effect`, `avg_reduction_percent`
- **Features:**
  - Treatment efficacy ranking
  - Best performer highlight
  - Detailed metrics table

### 3. 🧬 Mutation & Resistance
- **Type:** Heatmap (gene × mutation type)
- **Data Source:** `data/mutation_resistance.csv`
- **Columns Required:** `gene`, `mutation_type`, `resistance_level`, `frequency`
- **Features:**
  - Gene-level resistance heatmap
  - Top resistant mutations
  - Mutation statistics

### 4. 📊 Data Report
- **Type:** Summary metrics with export
- **Data Source:** `data/data_report.csv`
- **Columns Required:** `metric`, `value`, `unit`
- **Features:**
  - Key metrics display
  - CSV download capability
  - Statistics overview

## Usage

### Start Dashboard from CLI
```bash
# Using main.py
python main.py --mode dashboard

# Direct Streamlit launch
streamlit run dashboard.py
```

### Access Dashboard
- Open browser to: `http://localhost:8501`
- Default port: 8501 (Streamlit default)

### Dashboard Controls
- **Section Selection:** Use sidebar to toggle sections on/off
- **Data Export:** Download reports as CSV
- **Interactivity:** Zoom, pan, and hover on charts

## Data File Formats

### tumor_growth.csv
```
day,treatment,tumor_size
0,none,1000
1,none,1050
...
```

### treatment_comparison.csv
```
treatment,effect,avg_reduction_percent
chemotherapy,0.65,35.2
targeted_therapy,0.82,45.8
...
```

### mutation_resistance.csv
```
gene,mutation_type,resistance_level,frequency
TP53,missense,0.85,45.2
KRAS,missense,0.72,38.9
...
```

### data_report.csv
```
metric,value,unit
Total Cells Analyzed,122890,cells
Average Initial Tumor Size,1245,mm³
...
```

## Error Handling
- Missing files: Displays error message with file path
- Invalid columns: Shows required columns
- Data parsing errors: Caught and reported
- All sections are independent (one failure doesn't crash dashboard)

## Features
✅ Responsive layout with 4 sections  
✅ Interactive Plotly charts  
✅ Data validation and error handling  
✅ CSV export functionality  
✅ Real-time metric calculations  
✅ Section-based data loading  
✅ Custom styling and formatting  

## Dependencies
- streamlit
- pandas
- plotly

## Integration with Main App
The dashboard is integrated into `main.py` and can be launched via:
```bash
python main.py --mode dashboard
```

## Troubleshooting

**Charts not displaying?**
- Check CSV files exist in `data/` directory
- Verify column names match expected format
- Check data types (numeric, string, etc.)

**Dashboard loading slowly?**
- Large CSV files (>100MB) may take time
- Check available disk space
- Monitor memory usage

**Missing data?**
- Verify CSV files have data rows
- Check file permissions
- Ensure correct file encoding (UTF-8)
