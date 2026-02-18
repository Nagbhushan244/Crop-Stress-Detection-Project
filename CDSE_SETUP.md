# CDSE (Copernicus Data Space Ecosystem) Setup Guide

## Your Credentials

Your CDSE OAuth credentials are already configured in the project's `.env` file:

```
CDSE_CLIENT_ID=sh-c72464c8-95ca-4a34-aa01-bd2b8ea597f5
CDSE_CLIENT_SECRET=Kag1N4OqB35Cj9F4pY5gBMVxuuyPQMq7
```

## What You Can Do Now

With these credentials, you can:

✅ **Search for Sentinel-2 images** - Find available imagery for your study area
✅ **Download satellite data** - Get actual multispectral imagery
✅ **Extract spectral bands** - Process downloaded data
✅ **Calculate indices** - Compute NDVI, NDRE, GNDVI from real data
✅ **Classify stress** - Analyze crop health using real satellite imagery

## Quick Start

### 1. Test Authentication
```bash
cd "c:\Users\chand\OneDrive\Desktop\Capstone\crop_stress_detection"
& ".\venv\Scripts\Activate.ps1"
python examples/example3_download_sentinel.py
```

This will:
- Authenticate with CDSE
- Search for Sentinel-2 L2A products in the New Delhi region
- Show available products

### 2. Download Real Imagery

The script provides commented code to download the first product. Uncomment and modify as needed.

**Important:** Full Sentinel-2 scenes are ~600MB each and take 10-30 minutes to download depending on internet speed.

### 3. Process Your Own Study Area

Edit the coordinates in `example3_download_sentinel.py`:
```python
products = downloader.search_products(
    latitude=YOUR_LAT,          # Your area's latitude
    longitude=YOUR_LON,         # Your area's longitude
    buffer_km=5,                # Search radius in km
    start_date="2024-06-01",   # Start date
    end_date="2024-08-31",     # End date
    max_cloud_cover=20         # Max cloud coverage %
)
```

## CDSE API Features

### Search Sentinel-2 Data
```python
from src.data_download import CDSEDownloader

downloader = CDSEDownloader(client_id, client_secret)

# Find products
products = downloader.search_products(
    latitude=28.7041,
    longitude=77.1025,
    buffer_km=5,
    start_date='2024-01-01',
    end_date='2024-12-31',
    max_cloud_cover=20
)

print(f"Found {len(products)} products")
```

### Download a Product
```python
if products:
    product = products[0]
    filepath = downloader.download_product(
        product['Id'],
        product['Name']
    )
```

### Extract Bands
```python
# Get all required bands
bands = downloader.get_required_bands(filepath)
# Returns: RED, GREEN, BLUE, NIR, RED_EDGE

# Or extract specific band
red_band = downloader.extract_band(filepath, band_number=4)
```

### Calculate Indices from Real Data
```python
from src.indices_calculator import IndicesCalculator

calculator = IndicesCalculator()
indices = calculator.calculate_all_indices(bands)
# Returns: NDVI, NDRE, GNDVI
```

## CDSE API Endpoints

- **OAuth Token**: `https://cdse.dataspace.copernicus.eu/oauth/token`
- **OData Search**: `https://cdse.dataspace.copernicus.eu/odata/v1/Products`
- **Product Download**: `https://cdse.dataspace.copernicus.eu/odata/v1/Products('{id}')/$value`

## Sentinel-2 Bands Available

| Band | Wavelength | Resolution | Use Case |
|------|-----------|-----------|----------|
| B2 (Blue) | 490nm | 10m | Water penetration |
| B3 (Green) | 560nm | 10m | Vegetation |
| B4 (Red) | 665nm | 10m | Chlorophyll, NDVI |
| B5 (Red Edge) | 705nm | 20m | Vegetation stress (NDRE) |
| B6 (Red Edge) | 740nm | 20m | Vegetation stress |
| B7 (Red Edge) | 783nm | 20m | Vegetation stress |
| B8 (NIR) | 842nm | 10m | Vegetation, NDVI |
| B8A (Red Edge) | 865nm | 20m | Vegetation |
| B11 (SWIR) | 1610nm | 20m | Moisture |
| B12 (SWIR) | 2190nm | 20m | Moisture |

## Supported Indices

From real Sentinel-2 data:

- **NDVI** = (NIR - RED) / (NIR + RED) - Overall vegetation health
- **NDRE** = (NIR - Red Edge) / (NIR + Red Edge) - Vegetation stress early detection
- **GNDVI** = (NIR - GREEN) / (NIR + GREEN) - Green normalized difference

## Troubleshooting

### Authentication Fails
```
Error: CDSE authentication failed
```
Solution: Verify credentials in `.env` file match your CDSE account

### No Products Found
```
Found 0 products matching criteria
```
Solution:
- Try expanding the date range
- Increase `buffer_km` for larger area
- Increase `max_cloud_cover` threshold

### Download Interrupted
- Check internet connection
- Ensure you have at least 600MB free disk space
- Try downloading during off-peak hours (UTC 21:00 - 06:00 is usually faster)

### Memory Issues with Large Downloads
- Process tiles separately
- Use band-specific extraction instead of loading full product
- Stream data directly without saving to disk

## Data Usage & Licenses

Sentinel-2 data from CDSE is:
- ✅ Free to use for research and education
- ✅ Available for commercial use
- ✅ Governed by CC-BY-4.0 license
- ✅ No registration fee required

**Attribution required**: "Contains modified Copernicus Sentinel data [YYYY]"

## Next Steps

1. **Download test data** from your study area
2. **Calculate indices** using real satellite imagery
3. **Classify stress** on actual crop fields
4. **Validate results** against ground truth data
5. **Deploy pipeline** for operational monitoring

## Resources

- CDSE Portal: https://dataspace.copernicus.eu/
- Sentinel-2 Documentation: https://sentinel.esa.int/
- API Documentation: https://documentation.dataspace.copernicus.eu/
- Data Download: https://dataspace.copernicus.eu/browser/

---

**Your project is fully configured to work with real satellite data!**
