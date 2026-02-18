# CDSE OAuth Integration - Complete Setup Guide

## ✅ Credentials Configured

Your CDSE OAuth credentials have been securely configured in the `.env` file:

```env
CDSE_CLIENT_ID=sh-c72464c8-95ca-4a34-aa01-bd2b8ea597f5
CDSE_CLIENT_SECRET=Kag1N4OqB35Cj9F4pY5gBMVxuuyPQMq7
CDSE_API_URL=https://cdse.dataspace.copernicus.eu
```

## What is CDSE?

**Copernicus Data Space Ecosystem (CDSE)** is the new official platform for accessing Copernicus satellite data:

- ✅ Free Sentinel-2 multispectral imagery
- ✅ Modern OAuth2 authentication (replaces legacy SentinelHub)
- ✅ High-bandwidth downloads
- ✅ Open for research, education, and commercial use
- ✅ Real-time and archive data available

## Architecture Overview

```
Your Application
     ↓
CDSEDownloader (OAuth)
     ↓
CDSE API (Copernicus Data Space Ecosystem)
     ↓
Sentinel-2 Satellite Data
```

## Using CDSE with Your Project

### Import and Initialize

```python
from src.data_download import CDSEDownloader
import os

client_id = os.getenv('CDSE_CLIENT_ID')
client_secret = os.getenv('CDSE_CLIENT_SECRET')

downloader = CDSEDownloader(client_id, client_secret, output_dir="data/raw")
```

### Search for Imagery

```python
# Search for Sentinel-2 L2A products
products = downloader.search_products(
    latitude=28.7041,          # Your area
    longitude=77.1025,
    buffer_km=5,               # 5 km radius
    start_date='2024-01-01',   # Date range
    end_date='2024-12-31',
    max_cloud_cover=20         # Max 20% clouds
)

print(f"Found {len(products)} available products")
```

### Download and Process

```python
if products:
    # Get first product
    product = products[0]
    product_id = product['Id']
    product_name = product['Name']
    
    # Download (600MB+ per scene, takes 10-30 minutes)
    filepath = downloader.download_product(product_id, product_name)
    
    # Extract spectral bands
    bands = downloader.get_required_bands(filepath)
    # Returns: RED, GREEN, BLUE, NIR, RED_EDGE
```

### Calculate Indices from Real Data

```python
from src.indices_calculator import IndicesCalculator

calculator = IndicesCalculator()
indices = calculator.calculate_all_indices(bands)

print(f"NDVI range: {indices['NDVI'].min():.3f} to {indices['NDVI'].max():.3f}")
print(f"NDRE range: {indices['NDRE'].min():.3f} to {indices['NDRE'].max():.3f}")
print(f"GNDVI range: {indices['GNDVI'].min():.3f} to {indices['GNDVI'].max():.3f}")
```

### Classify Stress

```python
from src.stress_classifier import StressClassifier

classifier = StressClassifier()

for index_name, index_data in indices.items():
    stress_map = classifier.classify_stress(index_data, index_name)
    severity = classifier.severity_score(stress_map)
    print(f"{index_name} severity: {severity:.1f}/100")
```

## Complete Workflow Example

```python
#!/usr/bin/env python
"""Complete CDSE workflow - from download to stress analysis"""

import os
from pathlib import Path
from src.data_download import CDSEDownloader
from src.indices_calculator import IndicesCalculator
from src.stress_classifier import StressClassifier
from src.visualizer import Visualizer

# Setup
client_id = os.getenv('CDSE_CLIENT_ID')
client_secret = os.getenv('CDSE_CLIENT_SECRET')

downloader = CDSEDownloader(client_id, client_secret)
calculator = IndicesCalculator(output_dir="output")
classifier = StressClassifier()
visualizer = Visualizer(output_dir="output")

# 1. Search
print("Step 1: Searching for Sentinel-2 products...")
products = downloader.search_products(
    latitude=28.7041,
    longitude=77.1025,
    buffer_km=5,
    start_date='2024-06-01',
    end_date='2024-08-31',
    max_cloud_cover=20
)
print(f"Found {len(products)} products")

if not products:
    exit("No products found")

# 2. Download
print("\nStep 2: Downloading first product...")
product = products[0]
filepath = downloader.download_product(product['Id'], product['Name'])

# 3. Extract Bands
print("\nStep 3: Extracting spectral bands...")
bands = downloader.get_required_bands(filepath)
print(f"Extracted: {list(bands.keys())}")

# 4. Calculate Indices
print("\nStep 4: Calculating spectral indices...")
indices = calculator.calculate_all_indices(bands)
print(f"NDVI: {indices['NDVI'].min():.3f} - {indices['NDVI'].max():.3f}")
print(f"NDRE: {indices['NDRE'].min():.3f} - {indices['NDRE'].max():.3f}")

# 5. Classify Stress
print("\nStep 5: Classifying crop stress...")
classifications = {}
for name, data in indices.items():
    classifications[name] = classifier.classify_stress(data, name)

# 6. Visualize
print("\nStep 6: Creating visualizations...")
for name, data in indices.items():
    visualizer.plot_index(
        data, 
        title=f"{name} from Real Sentinel-2 Data",
        output_file=f"output/{product['Name']}_{name}.png"
    )

print("\n✓ Complete workflow finished!")
print(f"Output files saved to output/")
```

## Sentinel-2 Band Information

The project extracts and uses these bands:

| Band | Name | Wavelength | Resolution | Purpose |
|------|------|-----------|-----------|---------|
| B2 | Blue | 490nm | 10m | Water detection |
| B3 | Green | 560nm | 10m | Vegetation green |
| B4 | Red | 665nm | 10m | Chlorophyll (NDVI) |
| B5 | Red Edge | 705nm | 20m | Vegetation stress early |
| B8 | NIR | 842nm | 10m | Vegetation density (NDVI, NDRE) |

## Index Formulas

These are calculated from real Sentinel-2 data:

### NDVI (Normalized Difference Vegetation Index)
```
NDVI = (NIR - RED) / (NIR + RED)
Range: -1 to 1
> 0.7: Dense vegetation
0.5-0.7: Healthy crops
0.3-0.5: Moderate vegetation / crop stress
< 0.3: Severe stress / sparse vegetation
```

### NDRE (Normalized Difference Red Edge Index)
```
NDRE = (NIR - RED_EDGE) / (NIR + RED_EDGE)
Range: -1 to 1
More sensitive to stress than NDVI
Early indicator of crop problems
```

### GNDVI (Green Normalized Difference Vegetation Index)
```
GNDVI = (NIR - GREEN) / (NIR + GREEN)
Range: -1 to 1
Correlates with chlorophyll content
Useful in senescence phase
```

## Stress Classification

Pixels are classified into 4 categories:

| Class | Value | Color | Meaning |
|-------|-------|-------|---------|
| Healthy | 2 | Green | Good vegetation, normal |
| Mild | 1 | Orange | Some stress indicators |
| Severe | 0 | Red | Strong stress signals |
| No Data | 3 | Gray | Missing/invalid data |

Default thresholds (adjustable in config):
```
Severe: NDVI < 0.3 (Red)
Mild: 0.3 ≤ NDVI < 0.5 (Orange)
Healthy: NDVI ≥ 0.5 (Green)
```

## Download Specifications

### Data Size and Time
- **Single Scene Size**: 500-700 MB
- **Download Time**: 10-30 minutes (depends on internet speed)
- **Compressed Format**: .zip containing GeoTIFF files
- **Total Bands**: 13 multispectral bands per scene

### Data Quality
- **Level 2A (L2A)**: Atmospherically corrected (recommended)
- **Level 1C (L1C)**: Raw top-of-atmosphere (also available)
- **Cloud Masking**: SCL band provided for cloud detection
- **Spatial Resolution**: 10m (Bands 2,3,4,8) and 20m (Bands 5,6,7,8A,11,12)

## Working with Downloaded Data

### File Structure
```
data/raw/
└── PRODUCT_NAME.zip
    └── PRODUCT_NAME.SAFE/
        ├── GRANULE/
        │   └── L2A_*/
        │       └── IMG_DATA/
        │           ├── T*_B02_10m.jp2  (Blue)
        │           ├── T*_B03_10m.jp2  (Green)
        │           ├── T*_B04_10m.jp2  (Red)
        │           ├── T*_B05_20m.jp2  (Red Edge)
        │           └── T*_B08_10m.jp2  (NIR)
        └── MTD_MSIL2A.xml  (Metadata)
```

### Reading Individual Bands
```python
# Extract just one band
red_band = downloader.extract_band(product_path, band_number=4)
nir_band = downloader.extract_band(product_path, band_number=8)

print(f"Red band shape: {red_band.shape}")
print(f"Red band range: {red_band.min()} - {red_band.max()}")
```

## Performance Optimization

### For Large Areas
```python
# Split into smaller tiles
from shapely.geometry import box

# Process 5km x 5km tiles instead of large areas
tiles = generate_tiles(area, tile_size=5)  # 5km tiles

for tile in tiles:
    products = downloader.search_products(
        latitude=tile.centroid.y,
        longitude=tile.centroid.x,
        buffer_km=2.5,
        max_cloud_cover=15
    )
    # Process each tile separately
```

### Memory Management
```python
# Process one band at a time
import gc

for band_num in [4, 8, 5]:
    band = downloader.extract_band(filepath, band_num)
    # Process band
    process_band(band)
    del band
    gc.collect()  # Free memory
```

## Troubleshooting

### Authentication Issues
```
Error: CDSE authentication failed: Failed to resolve 'cdse.dataspace.copernicus.eu'
```
- Check internet connectivity
- Verify CDSE credentials in `.env`
- CDSE might be temporarily down (rare)

### No Products Found
```
Found 0 products matching criteria
```
Solutions:
- Expand date range (Sentinel-2 launched 2015)
- Increase `buffer_km` for larger search area
- Raise `max_cloud_cover` threshold
- Check for valid data in your region

### Download Timeout
```
Error: Download timeout after 300 seconds
```
Solutions:
- Try again during off-peak hours
- Download smaller region
- Use VPN or different connection
- Check disk space (need 600MB+)

## Next Steps

1. **Run Example 3** to test authentication
2. **Download a test scene** from your study area
3. **Process with real data** using indices calculator
4. **Validate results** against ground truth
5. **Deploy pipeline** for operational use

## Resources

- **CDSE Documentation**: https://documentation.dataspace.copernicus.eu/
- **Sentinel-2 Guide**: https://sentinel.esa.int/web/sentinel/user-guides/sentinel-2-msi
- **Data Download Portal**: https://dataspace.copernicus.eu/browser/
- **API Reference**: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/ApiReference.html

## Support

For issues with:
- **CDSE API**: Contact Copernicus Support
- **Project Code**: Check example files for implementation patterns
- **Satellite Data**: Consult Sentinel-2 documentation

---

**Your project is fully configured for real Sentinel-2 data processing!**

Start with Example 3 to download your first satellite scene:
```bash
python examples/example3_download_sentinel.py
```
