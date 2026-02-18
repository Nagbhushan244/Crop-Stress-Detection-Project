# Crop Stress Detection - Quick Reference

## Project Overview
Early detection of crop stress using Sentinel-2 satellite imagery and spectral indices (NDVI, NDRE, GNDVI).

## What You Have

### Complete Python Package Structure
- ✅ Data download module (Sentinel-2 imagery)
- ✅ Spectral indices calculator (NDVI, NDRE, GNDVI)
- ✅ Stress classification engine
- ✅ Visualization tools
- ✅ Complete pipeline orchestrator
- ✅ Utility functions and configuration management

### Example Scripts
- ✅ Example 1: Basic index calculation with synthetic data
- ✅ Example 2: Stress classification and analysis
- ✅ Example 3: Download real Sentinel-2 data
- ✅ Example 4: Complete end-to-end pipeline

### Documentation
- ✅ README.md (detailed documentation)
- ✅ SETUP_GUIDE.md (installation instructions)
- ✅ Code docstrings (in each module)

---

## Getting Started (3 Steps)

### Step 1: Install
```bash
cd crop_stress_detection
python setup.py
# Follow prompts to create virtual environment
```

### Step 2: Activate Virtual Environment
```bash
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### Step 3: Run First Example
```bash
python examples/example1_basic_indices.py
```

---

## Key Modules

### 1. **data_download.py** - Download Satellite Imagery
```python
from src.data_download import SentinelDownloader

downloader = SentinelDownloader(username, password)
products = downloader.search_products(
    latitude=28.7041,
    longitude=77.1025,
    buffer_km=5,
    start_date="2024-06-01",
    end_date="2024-08-31"
)
```

### 2. **indices_calculator.py** - Calculate Spectral Indices
```python
from src.indices_calculator import IndicesCalculator

calculator = IndicesCalculator()
indices = calculator.calculate_all_indices(bands)
# Returns: {'NDVI': array, 'NDRE': array, 'GNDVI': array}
```

### 3. **stress_classifier.py** - Classify Stress
```python
from src.stress_classifier import StressClassifier

classifier = StressClassifier()
for name, data in indices.items():
    classification = classifier.classify_stress(data, name)
```

### 4. **visualizer.py** - Create Maps and Charts
```python
from src.visualizer import Visualizer

visualizer = Visualizer()
visualizer.plot_index(ndvi_array, save_path="ndvi_map.png")
visualizer.create_dashboard(rgb, indices, classifications)
```

### 5. **pipeline.py** - Complete Workflow
```python
from src.pipeline import CropStressPipeline

pipeline = CropStressPipeline()
results = pipeline.run_full_pipeline()
```

---

## Spectral Indices Reference

| Index | Formula | Healthy Threshold | Use Case |
|-------|---------|------------------|----------|
| **NDVI** | (NIR - RED) / (NIR + RED) | > 0.4 | General vegetation |
| **NDRE** | (NIR - RED_EDGE) / (NIR + RED_EDGE) | > 0.3 | Early stress detection |
| **GNDVI** | (NIR - GREEN) / (NIR + GREEN) | > 0.35 | High biomass crops |

---

## Stress Classification

- **Healthy**: Index value above upper threshold (Green)
- **Mild Stress**: Index between thresholds (Orange)
- **Severe Stress**: Index below lower threshold (Red)
- **No Data**: Invalid/masked pixels (Gray)

---

## File Locations

| What | Where |
|------|-------|
| Downloaded imagery | `data/raw/` |
| Processed indices | `data/processed/` |
| Generated maps | `output/` |
| Configuration | `config/config.yaml` |
| Credentials | `.env` |

---

## Common Workflows

### Workflow 1: Analyze Your Own Data
```python
from src.indices_calculator import IndicesCalculator
from src.stress_classifier import StressClassifier
from src.visualizer import Visualizer

# Load your bands (RED, NIR, GREEN, RED_EDGE)
calculator = IndicesCalculator()
indices = calculator.calculate_all_indices(bands)

classifier = StressClassifier()
classifications = {name: classifier.classify_stress(data, name) 
                   for name, data in indices.items()}

visualizer = Visualizer()
visualizer.create_dashboard(rgb, indices, classifications)
```

### Workflow 2: Download and Analyze Sentinel-2
```python
from src.pipeline import CropStressPipeline

pipeline = CropStressPipeline()
results = pipeline.run_full_pipeline()
print(results['report'])
```

### Workflow 3: Time Series Analysis
```python
# Download multiple products
products = downloader.batch_download(..., limit=10)

# Process each
for product_path in products:
    bands = downloader.get_required_bands(product_path)
    indices = calculator.calculate_all_indices(bands)
    # Analyze temporal changes
```

---

## Configuration

Edit `config/config.yaml` to customize:
- Study area location (latitude, longitude, buffer)
- Date range for analysis
- Cloud cover threshold
- Index thresholds for stress classification
- Output formats

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Import errors | Ensure virtual env is activated and in project root |
| Missing dependencies | Run `pip install -r requirements.txt` |
| No Sentinel credentials | Register at https://scihub.copernicus.eu/ |
| Memory issues | Set `memory_efficient: true` in config |
| No imagery found | Check date range, study area, and cloud threshold |

---

## Next Steps for Your Capstone

1. **Data Collection**
   - Download Sentinel-2 imagery for your study area
   - Collect ground truth data (GPS coordinates of stress)
   - Document field conditions

2. **Analysis**
   - Calculate indices for multiple dates
   - Classify stress zones
   - Compare with ground truth (accuracy assessment)

3. **Enhancement** (optional)
   - Add machine learning classification
   - Implement multi-temporal analysis
   - Create web dashboard for monitoring

4. **Documentation**
   - Document methodology
   - Include accuracy metrics
   - Show before/after maps
   - Write final report

---

## File Structure Summary

```
crop_stress_detection/
├── src/                    # Main codebase
│   ├── data_download.py   # Sentinel-2 downloader
│   ├── indices_calculator.py  # Index calculations
│   ├── stress_classifier.py   # Classification logic
│   ├── visualizer.py      # Plotting and visualization
│   ├── pipeline.py        # Main workflow
│   └── utils.py           # Helper functions
├── examples/              # 4 complete examples
├── data/                  # Data storage (raw, processed)
├── output/                # Generated maps and reports
├── config/config.yaml     # Configuration
├── .env                   # Your credentials
└── README.md              # Full documentation
```

---

## Quick Commands

```bash
# Activate environment
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Run examples
python examples/example1_basic_indices.py
python examples/example2_stress_classification.py
python examples/example4_complete_pipeline.py

# Run your analysis
python -c "from src.pipeline import CropStressPipeline; CropStressPipeline().run_full_pipeline()"

# Check installation
python -c "import src; print('✓ Project imports successful')"

# View configuration
cat config/config.yaml

# Deactivate environment
deactivate
```

---

## Resources

- **Sentinel-2 Hub**: https://scihub.copernicus.eu/
- **Index Database**: https://www.indexdatabase.de/
- **Remote Sensing Guide**: https://sentinel.esa.int/
- **Python Rasterio**: https://rasterio.readthedocs.io/

---

## Support

- Check `README.md` for detailed documentation
- Review relevant example for your use case
- Check error messages - they're informative!
- Ensure `.env` file has correct credentials
- Verify virtual environment is activated

---

**Good luck with your capstone project!** 🚀
