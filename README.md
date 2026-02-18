# Crop Stress Detection Project

## Overview
Early detection of crop stress using multispectral indices (NDVI, NDRE, GNDVI) from satellite imagery.

## Features
- **Sentinel-2 Data Download**: Automated download from Copernicus Hub
- **Spectral Indices Calculation**: NDVI, NDRE, GNDVI computation
- **Stress Classification**: Categorize crops as healthy, mild stress, or severe stress
- **Visualization**: Create maps, charts, and dashboards
- **Reporting**: Generate detailed analysis reports

## Project Structure
```
crop_stress_detection/
├── config/
│   └── config.yaml              # Configuration parameters
├── data/
│   ├── raw/                     # Downloaded satellite data
│   └── processed/               # Processed indices and classifications
├── src/
│   ├── __init__.py
│   ├── data_download.py         # Sentinel-2 downloader
│   ├── indices_calculator.py    # Index calculations
│   ├── stress_classifier.py     # Stress classification
│   ├── visualizer.py            # Visualization tools
│   ├── pipeline.py              # Main workflow orchestrator
│   └── utils.py                 # Utility functions
├── notebooks/                   # Jupyter notebooks for exploration
├── output/                      # Generated maps and reports
├── .env.example                 # Example environment variables
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Installation & Setup

### 1. Prerequisites
- Python 3.8 or higher
- Git
- Virtual environment (recommended)

### 2. Clone/Setup Project
```bash
cd crop_stress_detection
```

### 3. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment
1. Rename `.env.example` to `.env`
2. Fill in Sentinel-2 credentials:
   ```
   SENTINEL_USERNAME=your_copernicus_username
   SENTINEL_PASSWORD=your_copernicus_password
   ```
3. Set study area coordinates and date range

### 6. Get Sentinel-2 Credentials
1. Register at: https://scihub.copernicus.eu/
2. Copy your credentials to `.env` file

## Usage

### Quick Start Example
```python
from src.pipeline import CropStressPipeline
import numpy as np

# Initialize pipeline
pipeline = CropStressPipeline()

# Run full workflow
results = pipeline.run_full_pipeline()

# Access results
indices = results['indices']
classifications = results['classifications']
report = results['report']
```

### Download Sentinel-2 Data
```python
pipeline.setup_downloader()
products = pipeline.download_sentinel_data(
    latitude=28.7041,
    longitude=77.1025,
    buffer_km=5,
    start_date="2024-06-01",
    end_date="2024-08-31",
    limit=5
)
```

### Calculate Indices
```python
from src.data_download import SentinelDownloader
from src.indices_calculator import IndicesCalculator

downloader = SentinelDownloader(username, password)
bands = downloader.get_required_bands("path/to/product")

calculator = IndicesCalculator()
indices = calculator.calculate_all_indices(bands)
```

### Classify Stress
```python
from src.stress_classifier import StressClassifier

classifier = StressClassifier()
classifications = {}

for name, index_data in indices.items():
    classifications[name] = classifier.classify_stress(
        index_data, name
    )
```

### Create Visualizations
```python
from src.visualizer import Visualizer

visualizer = Visualizer()
visualizer.plot_index(indices['NDVI'], save_path="output/ndvi.png")
visualizer.plot_classification(
    classifications['NDVI'], 
    save_path="output/stress_map.png"
)
visualizer.create_dashboard(rgb, indices, classifications)
```

## Spectral Indices

### NDVI (Normalized Difference Vegetation Index)
- **Formula**: (NIR - RED) / (NIR + RED)
- **Range**: -1 to +1
- **Application**: General vegetation health assessment
- **Healthy threshold**: > 0.4

### NDRE (Normalized Difference Red Edge Index)
- **Formula**: (NIR - RED_EDGE) / (NIR + RED_EDGE)
- **Range**: -1 to +1
- **Application**: More sensitive to chlorophyll, early stress detection
- **Healthy threshold**: > 0.3

### GNDVI (Green NDVI)
- **Formula**: (NIR - GREEN) / (NIR + GREEN)
- **Range**: -1 to +1
- **Application**: High biomass crops, nitrogen content estimation
- **Healthy threshold**: > 0.35

## Stress Classification
- **Severe Stress**: Index < lower threshold (0.2-0.3)
- **Mild Stress**: Index between lower and mid threshold
- **Healthy**: Index > upper threshold (0.3-0.4)

## Configuration
Edit `config/config.yaml` to customize:
- Study area location and buffer
- Date range for analysis
- Cloud cover threshold
- Spectral indices settings
- Output formats and compression

## Data Sources
- **Sentinel-2**: https://scihub.copernicus.eu/
- **Landsat**: https://earthexplorer.usgs.gov/
- **Earth Engine**: https://earthengine.google.com/

## Output Files
- `data/processed/`: GeoTIFF files of calculated indices
- `output/`: PNG visualizations and reports
- `analysis_report.txt`: Detailed statistical report

## Troubleshooting

### Sentinel-2 Download Issues
- Verify credentials are correct
- Check internet connection
- Ensure study area has available imagery (no permanent clouds)
- Check cloud cover threshold setting

### Memory Issues with Large Images
- Set `memory_efficient: true` in config
- Process imagery in tiles
- Reduce spatial resolution

### Missing Bands
- Verify Sentinel-2 Level-2A product
- Check for 10m resolution bands availability
- Ensure product is fully processed

## Performance Optimization
- Use Google Earth Engine for large-scale processing
- Implement parallel processing for multiple products
- Cache processed bands
- Use NumPy vectorization

## Future Enhancements
- [ ] Integration with Google Earth Engine
- [ ] Real-time monitoring dashboard
- [ ] Machine learning stress prediction model
- [ ] Multi-temporal analysis
- [ ] Drone image support
- [ ] Ground truth validation tools

## References
1. Sentinel-2 Technical Guide: https://sentinel.esa.int/
2. Spectral Indices: https://www.indexdatabase.de/
3. Remote Sensing for Agriculture: Liaghat et al. (2014)

## Authors
Capstone Team

## License
This project is for educational purposes.

## Contact
For questions or issues, please refer to project documentation.
