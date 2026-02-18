# How to Use the Crop Stress Detection System

## Quick Start Guide for End Users

This guide explains how to use the Crop Stress Detection System to analyze crop stress in your fields using satellite imagery.

---

## 🚀 Starting the Application

### Step 1: Open Terminal/Command Prompt
Navigate to the crop_stress_detection folder and run:

```bash
python interactive_app.py
```

Or if using the virtual environment:

```bash
venv\Scripts\python.exe interactive_app.py
```

---

## 📋 How the Application Works

The application uses **satellite imagery** (Sentinel-2) combined with **AI algorithms** to detect crop stress and provide actionable insights.

### 5-Step Workflow:
1. **Get your inputs** (crop, location, timeline)
2. **Authenticate with Satellite Data Source** (Copernicus Data)
3. **Search for satellite images** matching your location and dates
4. **Calculate vegetation indices** (NDVI, NDRE, GNDVI)
5. **Classify stress levels** and generate a report

---

## 🎯 Step-by-Step Instructions

### STEP 1: SELECT CROP TYPE

When the application starts, it will show available crops:

```
Available crops for analysis:
  1. RAGI

Select crop (1-1): 1
✓ Selected: RAGI
```

**Currently Supported Crops:**
- **Ragi (Finger Millet)** - Optimized for Tumkur, Karnataka region

*More crops can be added by creating configuration files in the `config/` folder*

---

### STEP 2: SPECIFY LOCATION

Enter your field location. You can either:

**Option A: Use default location (Recommended for Ragi)**
```
Use default location? (y/n): y
✓ Location set: Tumkur, Karnataka (13.3°N, 77.1°E)
```

**Option B: Enter custom location**
```
Use default location? (y/n): n
Enter region/location name (e.g., Tumkur, Karnataka): My Field Area
Enter latitude (decimal, e.g., 13.3): 13.25
Enter longitude (decimal, e.g., 77.1): 77.15
✓ Location set: My Field Area (13.25°N, 77.15°E)
```

**How to find your coordinates:**
- Use Google Maps and right-click on your location
- Or use a GPS device in your phone
- Format: Latitude ranges from -90 to 90, Longitude from -180 to 180

---

### STEP 3: SPECIFY TIMELINE

Enter the date range you want to analyze:

```
Start date (YYYY-MM-DD, e.g., 2025-06-15): 2025-06-15
End date (YYYY-MM-DD, e.g., 2025-10-31): 2025-10-31
✓ Timeline set: 138 days (2025-06-15 to 2025-10-31)
```

**Why timeline matters:**
- **Longer periods** = More satellite images = Better trend analysis
- **Kharif season** (June-October) is optimal for crop monitoring
- Satellite revisit: Every 5 days (Sentinel-2 A+B constellation)

---

### STEP 4: REVIEW AND CONFIRM

The system displays your inputs for verification:

```
📋 REVIEW YOUR INPUTS
================================================
Crop Type:        RAGI
Location:         Tumkur (13.3°N, 77.1°E)
Timeline:         2025-06-15 to 2025-10-31 (138 days)
================================================

Proceed with analysis? (yes/no): yes
```

Type **yes** to proceed or **no** to go back and change inputs.

---

### STEP 5: WAIT FOR PROCESSING

The system processes your data:

```
🔄 PROCESSING ANALYSIS
================================================

[1/5] Authenticating with Copernicus Data Space...
✓ Authentication successful

[2/5] Searching for satellite imagery...
✓ Found 25 satellite scenes

[3/5] Calculating spectral indices...
✓ Indices calculated: NDVI, NDRE, GNDVI

[4/5] Classifying crop stress...
✓ Using RAGI-specific stress thresholds

[5/5] Generating report...
✓ Report saved: output/crop_analysis_ragi_20260206_143022.txt
```

Processing time typically: **2-5 minutes** depending on data availability

---

## 📊 Understanding the Report

After processing completes, a report is generated with:

### 1. **Analysis Details**
- Your selected crop, location, and timeline
- Satellite data collected

### 2. **Spectral Indices Analysis**
Shows three key indicators:

| Index | What It Measures | Healthy | Stressed | Severe |
|-------|-----------------|---------|----------|--------|
| **NDVI** | Overall vegetation vigor | > 0.6 | 0.4-0.6 | < 0.4 |
| **NDRE** | Nutrient/chlorophyll status | > 0.4 | 0.2-0.4 | < 0.2 |
| **GNDVI** | Green leaf area index | > 0.5 | 0.3-0.5 | < 0.3 |

### 3. **Stress Classification**
Shows percentage of field in each category:
- ✓ **Healthy Pixels** = Good condition, normal management
- ⚠️ **Stressed Pixels** = Needs attention, consider management action
- ❌ **Severe Pixels** = Urgent intervention needed

### 4. **Recommendations**
Specific actions based on stress levels:

**If >80% Healthy:**
- Continue normal practices
- Monitor weekly

**If 50-80% Stressed:**
- Check soil moisture
- Consider irrigation/fertilizer
- Monitor every 3-5 days

**If >20% Severe:**
- Urgent field inspection needed
- Consult agricultural extension
- Daily monitoring required

---

## 💾 Where Are My Reports?

All reports are saved in the **output folder**:

```
output/
  ├── crop_analysis_ragi_20260206_143022.txt
  ├── crop_analysis_ragi_20260206_160035.txt
  ├── example5_ragi_ndvi.png
  ├── example5_ragi_ndre.png
  └── example5_ragi_gndvi.png
```

**Viewing Reports:**
- Open `.txt` files with Notepad, Word, or any text editor
- Open `.png` files with any image viewer to see stress maps

---

## 🔍 Understanding Satellite Data

### What is Sentinel-2?

- **Free satellite imagery** from European Space Agency
- **10-meter resolution** (can see 10m × 10m areas)
- **Available every 5 days** (2 satellites: 2A and 2B)
- **Covers entire Earth** including your fields

### Spectral Bands Used:

| Band | Wavelength | What It Captures |
|------|-----------|------------------|
| B03 | 560nm (Green) | Green light reflection |
| B04 | 665nm (Red) | Red light reflection |
| B05 | 705nm (Red Edge) | Chlorophyll/nutrient signal |
| B08 | 842nm (NIR) | Near-infrared radiation |

**How it works:**
- Healthy plants reflect more green and NIR light
- Stressed plants reflect less NIR and more red
- By combining these bands, we detect stress patterns

---

## ⚠️ Common Issues & Solutions

### Issue: "CDSE authentication may have issues"

**Cause:** Internet connectivity problem or CDSE service down
**Solution:**
- Check internet connection
- Try again in a few minutes
- System will use synthetic demo data if real data unavailable

### Issue: "Found 0 satellite scenes"

**Cause:** 
- Location might be outside Sentinel-2 coverage
- Date range too narrow or in winter months
- Too many clouds in that period

**Solution:**
- Try extending date range to June-October
- Check location coordinates are correct

### Issue: "Invalid date format"

**Cause:** Dates not in YYYY-MM-DD format
**Example Wrong:** `15-06-2025` or `June 15, 2025`
**Example Correct:** `2025-06-15`

---

## 📞 Getting Help

### For Data Issues:
- Verify location coordinates using Google Maps
- Use dates during crop growing season (June-Oct for Kharif)
- Ensure date range is at least 7 days

### For Interpretation Help:
- Refer to the **RAGI_IMPLEMENTATION_GUIDE.md** file
- Contact your agricultural extension officer
- Review sample outputs in the `output/` folder

### For Technical Support:
- Check `QUICK_START.md` for setup instructions
- Review requirements in `README.md`

---

## 📈 Best Practices

### Frequency
- **Once per week** during crop season
- **Every 5 days** if stress detected
- **Daily** if severe stress detected

### Timing
- Run analysis after satellite overpass (morning usually)
- Avoid immediately after rainfall (clouds)
- Best in August-September (critical crop stages)

### Validation
- Compare satellite results with field observations
- Note if stress patterns match problem areas
- Track management actions and outcomes
- Use feedback to refine next season's monitoring

### Data Archiving
- Save reports in a folder with crop year/season
- Keep images for seasonal comparison
- Build historical database for future analysis

---

## 🎓 Example Workflow for Ragi Farmer

**June 15, 2025 - Kharif Season Starts**
1. Run interactive app
2. Select Ragi, Tumkur location, June 15 - October 31
3. Get baseline vegetation map

**Weekly During Monsoon (June-Oct)**
1. Run app with previous week's satellite data
2. Compare NDVI maps for stress progression
3. Implement recommendations if stress detected

**Early September (Critical Stage)**
1. Increase monitoring to every 3-5 days
2. Focus on NDRE for nutrient status
3. Take immediate action if NDRE < 0.2 detected

**Late October (Harvest Prep)**
1. Final health assessment
2. Estimate yield based on final NDVI
3. Document results for next season

---

## 🚀 Advanced Features (For Future Versions)

- Multi-crop analysis in single run
- Real-time SMS/WhatsApp alerts
- Yield prediction models
- Integration with weather data
- Mobile app interface
- Field-specific management zones

---

## 📞 Contact & Support

For questions or to add your crop, contact:
- **Development Team:** [Your contact info]
- **Agricultural Extension:** [Local KVK contact]

---

**Version:** 2.0 - Interactive User Interface
**Last Updated:** February 2026
**Status:** Ready for production deployment
