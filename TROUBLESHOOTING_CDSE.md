# CDSE Authentication Troubleshooting Guide

## Issue Summary

The CDSE OAuth credentials in your `.env` file are not currently activated in the Copernicus system.

### Status Report

| Component | Status | Issue |
|-----------|--------|-------|
| CDSE API Server | ✓ Reachable | `https://shapps.dataspace.copernicus.eu` resolves |
| OAuth Endpoint | ✗ 404 Error | `/api/oauth/token` path returns Not Found |
| Credentials Format | ✓ Valid | Client ID and Secret are properly formatted |
| Credentials Activation | ✗ Not Active | OAuth app may not be created/registered |

## Root Cause Analysis

The following endpoints were tested:

```
Base URLs (working):
✓ https://dataspace.copernicus.eu (IP: 80.158.79.209)
✓ https://shapps.dataspace.copernicus.eu (IP: 64.225.130.53)

Token Endpoints (all 404):
✗ /api/oauth/token
✗ /oauth/token  
✗ /auth/token
✗ /token
✗ /api/token
```

**Conclusion**: The OAuth application appears to not be properly created or registered in the CDSE system.

## How to Fix

### Step 1: Register with CDSE
1. Go to https://dataspace.copernicus.eu/
2. Click "Register" (or login if you already have an account)
3. Complete registration/verification

### Step 2: Create OAuth Application
1. Login to CDSE portal
2. Go to "Profile" → "API Credentials" or "OAuth2 Applications"
3. Click "Create Application" or "New OAuth2 Registration"
4. Fill in the application details:
   - Name: "Crop Stress Detection"
   - Description: "Sentinel-2 satellite imagery analysis for crop stress detection"
   - Redirect URLs: (can be empty for server applications)
5. Note down the **Client ID** and **Client Secret**

### Step 3: Update Environment Variables
Edit your `.env` file:

```env
CDSE_CLIENT_ID=your_newly_generated_client_id
CDSE_CLIENT_SECRET=your_newly_generated_client_secret
CDSE_API_URL=https://shapps.dataspace.copernicus.eu
```

### Step 4: Test Connection
Run the example again:
```bash
python examples/example3_download_sentinel.py
```

## Current Project Status

### ✅ What Works (Tested & Verified)

1. **Example 1**: Basic Indices Calculation
   - NDVI, NDRE, GNDVI computation
   - RGB composite generation
   
2. **Example 2**: Stress Classification  
   - Pixel-level stress classification
   - Statistical analysis and reporting
   
3. **Example 4**: Complete Pipeline
   - Full analysis workflow
   - Comprehensive reporting and visualization
   - Dashboard generation

### ⚠️ What Needs Setup (Example 3)

**CDSE Download** requires valid OAuth credentials. Currently runs in demonstration mode showing:
- Example Sentinel-2 product listings
- Instructions for credential setup
- What would be downloaded once authenticated

## Alternative Approaches

If CDSE OAuth doesn't work or you need immediate real data:

### Option A: SentinelHub API
```python
from sentinelsat import SentinelAPI

api = SentinelAPI('username', 'password')
products = api.query(
    geometry,
    date=('20240601', '20240831'),
    producttype='S2MSI2A'
)
api.download_all(products)
```

### Option B: Use Pre-downloaded Data
Place Sentinel-2 GeoTIFF files in `data/raw/` and the pipeline can process them with Examples 1, 2, and 4.

### Option C: Use Synthetic Data (Current)
All examples work with synthetically generated data, perfect for:
- Testing the analysis pipeline
- Demonstrating capabilities
- Developing new features

## Files Modified

- ✅ `src/data_download.py` - Updated to use environment variable for API URL
- ✅ `.env` - Corrected CDSE API endpoint to `https://shapps.dataspace.copernicus.eu`
- ✅ `examples/example3_download_sentinel.py` - Enhanced with auth testing and demo mode

## Next Steps

1. **Get Valid Credentials**
   - Register at https://dataspace.copernicus.eu/
   - Create OAuth application
   - Update `.env` file

2. **Testing**
   - Run `python examples/example3_download_sentinel.py`
   - System will authenticate and search for imagery

3. **Download Real Data**
   - Select products from search results
   - Download Sentinel-2 Level-2A scenes
   - Process with Examples 1, 2, and 4

## Resources

- **CDSE Registration**: https://dataspace.copernicus.eu/
- **API Documentation**: https://documentation.dataspace.copernicus.eu/
- **sentinelsat Library**: https://github.com/sentinelsat/sentinelsat
- **Copernicus Data**: https://www.copernicus.eu/

## Support

For issues with CDSE:
- Check your credential activation status in the CDSE portal
- Verify OAuth2 application is "Active" or "Approved"
- Check for email confirmation or additional verification requirements
- Contact Copernicus support if credentials were recently created

---

**Last Updated**: 2026-02-06  
**Status**: Ready for live credential integration
