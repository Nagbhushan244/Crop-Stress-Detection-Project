#!/usr/bin/env python3
"""
CROP STRESS DETECTION PROJECT - GETTING STARTED GUIDE
=====================================================

This script provides an interactive guide to get you started with the project.
Run: python START_HERE.py
"""

import os
import sys
from pathlib import Path


def print_header(text, width=70):
    """Print formatted header"""
    print("\n" + "="*width)
    print(text.center(width))
    print("="*width + "\n")


def print_section(text, width=70):
    """Print formatted section"""
    print("\n" + "-"*width)
    print(text)
    print("-"*width + "\n")


def check_files():
    """Verify project files are present"""
    required_files = [
        'src/__init__.py',
        'src/data_download.py',
        'src/indices_calculator.py',
        'src/stress_classifier.py',
        'src/visualizer.py',
        'src/pipeline.py',
        'src/utils.py',
        'examples/example1_basic_indices.py',
        'examples/example2_stress_classification.py',
        'examples/example3_download_sentinel.py',
        'examples/example4_complete_pipeline.py',
        'config/config.yaml',
        'requirements.txt',
        'README.md',
        'SETUP_GUIDE.md',
        'QUICK_REFERENCE.md'
    ]
    
    print_section("Checking Project Files")
    
    all_present = True
    for filepath in required_files:
        if Path(filepath).exists():
            print(f"  ✓ {filepath}")
        else:
            print(f"  ✗ {filepath} (MISSING)")
            all_present = False
    
    return all_present


def show_project_structure():
    """Display project structure"""
    print_section("Project Structure")
    
    structure = """
crop_stress_detection/
├── src/                              # Main Python package
│   ├── data_download.py             # Sentinel-2 downloader
│   ├── indices_calculator.py        # NDVI, NDRE, GNDVI calculator
│   ├── stress_classifier.py         # Stress classification
│   ├── visualizer.py                # Map and chart visualization
│   ├── pipeline.py                  # Main workflow orchestrator
│   └── utils.py                     # Utility functions
│
├── examples/                         # Runnable example scripts
│   ├── example1_basic_indices.py    # Learn: Calculate indices
│   ├── example2_stress_classification.py  # Learn: Classify stress
│   ├── example3_download_sentinel.py     # Learn: Download data
│   └── example4_complete_pipeline.py     # Learn: Full workflow
│
├── data/                            # Data storage
│   ├── raw/                        # Downloaded satellite imagery
│   └── processed/                  # Calculated indices
│
├── output/                         # Generated outputs
│   ├── *.png                      # Maps and visualizations
│   └── *.txt                      # Reports
│
├── config/                        # Configuration
│   └── config.yaml               # Settings for analysis
│
├── Documentation Files:
│   ├── README.md                 # Full documentation
│   ├── SETUP_GUIDE.md           # Installation guide
│   ├── QUICK_REFERENCE.md       # Quick API reference
│   ├── QUICK_START.md           # Project overview
│   └── START_HERE.py            # This file
│
├── Configuration Files:
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example             # Template for credentials
│   ├── .gitignore               # Git ignore rules
│   └── setup.py                 # Automated setup script
"""
    
    print(structure)


def show_quick_start():
    """Display quick start instructions"""
    print_section("Quick Start (3 Steps)")
    
    print("""
STEP 1: Run Setup Script
─────────────────────────
  Windows:  python setup.py
  Linux/Mac: python3 setup.py

STEP 2: Activate Virtual Environment
──────────────────────────────────────
  Windows:   venv\\Scripts\\activate
  Linux/Mac: source venv/bin/activate

STEP 3: Run First Example
──────────────────────────
  python examples/example1_basic_indices.py

If you see PNG files in 'output/' folder, you're ready to go!
    """)


def show_examples():
    """Show example descriptions"""
    print_section("4 Example Scripts")
    
    examples = [
        {
            'name': 'Example 1: Basic Indices',
            'file': 'example1_basic_indices.py',
            'desc': 'Calculate NDVI, NDRE, GNDVI from synthetic crop data',
            'output': 'Index maps and comparison charts'
        },
        {
            'name': 'Example 2: Stress Classification',
            'file': 'example2_stress_classification.py',
            'desc': 'Classify crops into Healthy/Mild/Severe stress categories',
            'output': 'Stress maps, reports, and statistics'
        },
        {
            'name': 'Example 3: Download Sentinel-2',
            'file': 'example3_download_sentinel.py',
            'desc': 'Download real satellite imagery from Copernicus Hub',
            'output': 'Guide to accessing real satellite data'
        },
        {
            'name': 'Example 4: Complete Pipeline',
            'file': 'example4_complete_pipeline.py',
            'desc': 'Full workflow from data to analysis report',
            'output': 'Dashboard, maps, histograms, and report'
        }
    ]
    
    for i, ex in enumerate(examples, 1):
        print(f"{i}. {ex['name']}")
        print(f"   File:   {ex['file']}")
        print(f"   Desc:   {ex['desc']}")
        print(f"   Output: {ex['output']}\n")


def show_modules():
    """Show module descriptions"""
    print_section("Core Modules")
    
    modules = [
        {
            'name': 'data_download.py',
            'class': 'SentinelDownloader',
            'purpose': 'Download Sentinel-2 imagery from Copernicus Hub'
        },
        {
            'name': 'indices_calculator.py',
            'class': 'IndicesCalculator',
            'purpose': 'Calculate NDVI, NDRE, GNDVI spectral indices'
        },
        {
            'name': 'stress_classifier.py',
            'class': 'StressClassifier',
            'purpose': 'Classify crop stress and generate statistics'
        },
        {
            'name': 'visualizer.py',
            'class': 'Visualizer',
            'purpose': 'Create maps, charts, dashboards, and reports'
        },
        {
            'name': 'pipeline.py',
            'class': 'CropStressPipeline',
            'purpose': 'Orchestrate complete analysis workflow'
        },
        {
            'name': 'utils.py',
            'class': 'Various',
            'purpose': 'Configuration, environment, and file utilities'
        }
    ]
    
    for mod in modules:
        print(f"📄 {mod['name']}")
        print(f"   Class:   {mod['class']}")
        print(f"   Purpose: {mod['purpose']}\n")


def show_requirements():
    """Show requirements"""
    print_section("Requirements for Installation")
    
    print("""
✓ Python 3.8 or higher
✓ 2GB free disk space
✓ Internet connection (for dependencies and data download)
✓ Code editor (VS Code recommended)

For Sentinel-2 data:
✓ Register at https://scihub.copernicus.eu/ (free)
    """)


def show_spectral_indices():
    """Show spectral indices information"""
    print_section("Spectral Indices Reference")
    
    print("""
NDVI (Normalized Difference Vegetation Index)
──────────────────────────────────────────────
  Formula:  (NIR - RED) / (NIR + RED)
  Range:    -1 to +1
  Healthy:  > 0.4
  Use:      General vegetation health
  
NDRE (Normalized Difference Red Edge Index)
─────────────────────────────────────────────
  Formula:  (NIR - RED_EDGE) / (NIR + RED_EDGE)
  Range:    -1 to +1
  Healthy:  > 0.3
  Use:      Early stress detection, chlorophyll
  
GNDVI (Green Normalized Difference Vegetation Index)
───────────────────────────────────────────────────────
  Formula:  (NIR - GREEN) / (NIR + GREEN)
  Range:    -1 to +1
  Healthy:  > 0.35
  Use:      High biomass crops, nitrogen content

Stress Classification
─────────────────────
  Healthy:        Index > upper threshold    (Green)
  Mild Stress:    Lower < Index < Upper      (Orange)
  Severe Stress:  Index < lower threshold    (Red)
  No Data:        Invalid/masked pixels      (Gray)
    """)


def show_documentation_guide():
    """Show documentation guide"""
    print_section("Documentation Guide")
    
    docs = [
        {
            'file': 'README.md',
            'content': 'Complete project documentation, API reference, data sources'
        },
        {
            'file': 'SETUP_GUIDE.md',
            'content': 'Step-by-step installation instructions and troubleshooting'
        },
        {
            'file': 'QUICK_REFERENCE.md',
            'content': 'Quick API lookup, common workflows, code snippets'
        },
        {
            'file': 'QUICK_START.md',
            'content': 'Project overview, capabilities, capstone timeline'
        },
        {
            'file': 'Code Docstrings',
            'content': 'Every module and function has detailed docstrings'
        }
    ]
    
    for doc in docs:
        print(f"📚 {doc['file']}")
        print(f"   {doc['content']}\n")


def show_next_steps():
    """Show next steps"""
    print_section("Your Next Steps")
    
    print("""
1. RUN SETUP
   ──────────
   python setup.py
   → Creates virtual environment and installs dependencies
   
2. ACTIVATE ENVIRONMENT
   ────────────────────
   Windows:   venv\\Scripts\\activate
   Linux/Mac: source venv/bin/activate
   
3. RUN EXAMPLES (in order)
   ────────────────────────
   python examples/example1_basic_indices.py
   python examples/example2_stress_classification.py
   python examples/example4_complete_pipeline.py
   
4. READ DOCUMENTATION
   ───────────────────
   Start with README.md for comprehensive guide
   Use QUICK_REFERENCE.md for API details
   
5. CONFIGURE YOUR STUDY AREA
   ──────────────────────────
   Edit .env file with your coordinates
   Edit config/config.yaml for analysis parameters
   
6. START YOUR ANALYSIS
   ────────────────────
   Download Sentinel-2 data for your area
   Run the pipeline on your data
   Analyze results and generate report

7. FOR YOUR CAPSTONE
   ──────────────────
   Collect ground truth data
   Compare model results with ground truth
   Calculate accuracy metrics
   Document methodology and findings
    """)


def show_troubleshooting():
    """Show troubleshooting tips"""
    print_section("Quick Troubleshooting")
    
    print("""
Problem: "module not found" error
Solution: Ensure virtual environment is activated

Problem: Missing dependencies
Solution: pip install -r requirements.txt

Problem: No Sentinel-2 credentials
Solution: Register at https://scihub.copernicus.eu/

Problem: Memory issues
Solution: Set memory_efficient: true in config.yaml

Problem: No imagery found
Solution: Check date range, study area, cloud threshold

Problem: ModuleNotFoundError
Solution: Make sure you're in the project root directory

Problem: GDAL issues
Solution: GDAL is included in requirements.txt

For more help: Check SETUP_GUIDE.md troubleshooting section
    """)


def show_resources():
    """Show helpful resources"""
    print_section("Resources & Links")
    
    print("""
📡 Data Sources
─────────────
• Sentinel-2 Hub:     https://scihub.copernicus.eu/
• Landsat Hub:        https://earthexplorer.usgs.gov/
• Earth Engine:       https://earthengine.google.com/

📚 Learning Resources
────────────────────
• Sentinel-2 Guide:   https://sentinel.esa.int/
• Index Database:     https://www.indexdatabase.de/
• Rasterio Docs:      https://rasterio.readthedocs.io/
• GeoPandas Docs:     https://geopandas.org/

🎓 Remote Sensing Concepts
──────────────────────────
• Spectral Indices:   NDVI, NDRE, GNDVI, SAVI, etc.
• Vegetation Indices: Measure greenness and health
• Crop Stress:        Water, nutrient, disease, pest
• Satellite Data:     Multispectral, hyperspectral

🛠️ Tools Used
─────────────
• Python:      Programming language
• NumPy:       Array operations
• Matplotlib:  Visualization
• Rasterio:    Geospatial file I/O
• GDAL:        Geospatial data abstraction
• Sentinel-2:  Free satellite imagery
    """)


def show_capstone_timeline():
    """Show suggested capstone timeline"""
    print_section("Suggested Capstone Timeline")
    
    print("""
WEEK 1-2: Understanding the System
───────────────────────────────────
□ Install project and run all 4 examples
□ Read all documentation
□ Understand spectral indices (NDVI, NDRE, GNDVI)
□ Learn about satellite data and remote sensing

WEEK 3-4: Data Collection
──────────────────────────
□ Register for Sentinel-2 credentials
□ Select your study area (farm/field)
□ Download satellite imagery (2-3 dates minimum)
□ Collect ground truth data (GPS coordinates, photos)
□ Document field conditions (weather, irrigation, pests)

WEEK 5-7: Analysis & Validation
────────────────────────────────
□ Calculate spectral indices for your data
□ Classify stress zones
□ Create stress maps
□ Compare with ground truth
□ Calculate accuracy metrics (accuracy, precision, recall)

WEEK 8-9: Enhancement & Refinement
──────────────────────────────────
□ Optimize threshold parameters
□ Create final visualizations
□ Generate comprehensive report
□ Prepare presentation materials

WEEK 10: Documentation & Presentation
──────────────────────────────────────
□ Write methodology section
□ Include accuracy assessment tables
□ Provide before/after maps
□ Document findings and recommendations
□ Create presentation slides
    """)


def main():
    """Main menu"""
    print_header("CROP STRESS DETECTION PROJECT", 70)
    print("""
    Using Multispectral Indices (NDVI, NDRE, GNDVI)
    for Early Detection of Crop Stress
    """)
    
    # Check files
    if not check_files():
        print("\n⚠️  WARNING: Some files are missing!")
        print("Make sure you're in the correct directory:\n")
        print(f"   {Path.cwd()}\n")
    
    while True:
        print_header("MENU")
        menu_options = [
            ("View Project Structure", show_project_structure),
            ("Quick Start (3 Steps)", show_quick_start),
            ("4 Example Scripts", show_examples),
            ("6 Core Modules", show_modules),
            ("Requirements Check", show_requirements),
            ("Spectral Indices", show_spectral_indices),
            ("Documentation Guide", show_documentation_guide),
            ("Your Next Steps", show_next_steps),
            ("Troubleshooting Tips", show_troubleshooting),
            ("Resources & Links", show_resources),
            ("Capstone Timeline", show_capstone_timeline),
            ("Exit", None)
        ]
        
        for i, (option, _) in enumerate(menu_options, 1):
            print(f"  {i}. {option}")
        
        try:
            choice = input("\nSelect an option (1-12): ").strip()
            choice_idx = int(choice) - 1
            
            if 0 <= choice_idx < len(menu_options):
                option_name, option_func = menu_options[choice_idx]
                
                if option_func is None:
                    print_header("GOODBYE!")
                    print("Good luck with your capstone project! 🚀\n")
                    break
                else:
                    option_func()
                    input("\nPress Enter to continue...")
            else:
                print("Invalid option. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a number.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProject setup assistant closed.")
    except Exception as e:
        print(f"\nError: {e}")
