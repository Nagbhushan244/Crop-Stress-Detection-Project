# Crop Stress Detection - Setup Instructions

## Quick Start (5 minutes)

### 1. Prerequisites
- Python 3.8+
- 2GB free disk space
- Internet connection (for downloading dependencies and data)

### 2. Installation Steps

#### Windows PowerShell:
```powershell
# Navigate to project directory
cd crop_stress_detection

# Run setup script
python setup.py

# Activate virtual environment
venv\Scripts\activate

# Install dependencies (if setup.py didn't do this)
pip install -r requirements.txt
```

#### Linux/macOS:
```bash
# Navigate to project directory
cd crop_stress_detection

# Run setup script
python setup.py

# Activate virtual environment
source venv/bin/activate

# Install dependencies (if setup.py didn't do this)
pip install -r requirements.txt
```

### 3. Configure Credentials
1. Open `.env` file
2. Add your Copernicus credentials:
   ```
   SENTINEL_USERNAME=your_username
   SENTINEL_PASSWORD=your_password
   ```
3. Set your study area (default: New Delhi)
4. Save file

### 4. Test Installation
```bash
python examples/example1_basic_indices.py
```

If you see output files in `output/`, installation is successful!

## Directory Structure

```
crop_stress_detection/
├── venv/                       # Virtual environment (created by setup)
├── src/                        # Main source code
│   ├── __init__.py
│   ├── data_download.py       # Sentinel-2 downloader
│   ├── indices_calculator.py  # Index calculations
│   ├── stress_classifier.py   # Stress classification
│   ├── visualizer.py          # Visualization
│   ├── pipeline.py            # Main workflow
│   └── utils.py               # Utility functions
├── examples/                   # Example scripts
│   ├── example1_basic_indices.py
│   ├── example2_stress_classification.py
│   ├── example3_download_sentinel.py
│   └── example4_complete_pipeline.py
├── data/
│   ├── raw/                   # Downloaded satellite images
│   └── processed/             # Processed indices
├── output/                    # Generated maps and reports
├── notebooks/                 # Jupyter notebooks
├── config/
│   └── config.yaml           # Configuration
├── .env                       # Environment variables (create from .env.example)
├── .env.example              # Example environment file
├── requirements.txt          # Python dependencies
├── setup.py                  # Setup script
└── README.md                 # Full documentation
```

## Troubleshooting

### Virtual Environment Issues
```bash
# Recreate virtual environment
python -m venv venv --clear
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Missing Dependencies
```bash
# Reinstall all dependencies
pip install --upgrade -r requirements.txt
```

### GDAL Issues (if you encounter them)
```bash
# GDAL can be tricky - if you have issues:
pip install GDAL==$(gdal-config --version)
```

### Import Errors
Make sure you're in the project root directory and the virtual environment is activated:
```bash
# Check current directory
pwd  # Linux/macOS or cd (Windows)

# Verify Python is from venv
which python  # Linux/macOS
where python  # Windows
```

## Running Examples

### Example 1: Basic Index Calculation
```bash
python examples/example1_basic_indices.py
```
Learn basic NDVI, NDRE, GNDVI calculations

### Example 2: Stress Classification
```bash
python examples/example2_stress_classification.py
```
Classify crops into stress categories and generate reports

### Example 3: Download Sentinel-2 Data
```bash
python examples/example3_download_sentinel.py
```
Search and download real satellite imagery (requires credentials)

### Example 4: Complete Pipeline
```bash
python examples/example4_complete_pipeline.py
```
Full workflow from data to analysis report

## Next Steps

1. **Explore Examples**: Run all 4 examples to understand the system
2. **Read Documentation**: Check README.md for detailed API documentation
3. **Configure Study Area**: Edit `.env` with your field coordinates
4. **Download Real Data**: Use Example 3 to download Sentinel-2 imagery
5. **Analyze Your Data**: Use the pipeline to process your satellite images

## Getting Sentinel-2 Credentials

1. Visit: https://scihub.copernicus.eu/
2. Click "Sign up"
3. Fill in registration form
4. Verify email
5. Log in and get your credentials
6. Add to `.env` file

## Documentation

- **README.md**: Full project documentation
- **config/config.yaml**: Configuration parameters
- **src/*.py**: Individual module documentation (in docstrings)

## Performance Tips

- For large areas, use Google Earth Engine integration (coming soon)
- Set `memory_efficient: true` in config for large rasters
- Use `num_processes` parameter to parallelize processing
- Cloud-free imagery works best (use max_cloud_cover threshold)

## Support

For issues:
1. Check troubleshooting section above
2. Review specific example related to your task
3. Check configuration in `config/config.yaml`
4. Review error logs in terminal output

## What's Next?

Once setup is complete, check the **Examples** section in README.md for:
- How to calculate indices
- How to classify stress
- How to download real Sentinel-2 data
- How to create custom pipelines
