"""
Example 5: Ragi (Finger Millet) Stress Detection - Tumkur Analysis
Specialized for identifying drought, heat, and nutrient stress in ragi crops
using Sentinel-2 data from Tumkur/Karnataka region
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_download import CDSEDownloader
from src.indices_calculator import IndicesCalculator
from src.stress_classifier import StressClassifier
from src.visualizer import Visualizer
from src.utils import EnvironmentManager
import logging
import os
import yaml
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_ragi_config():
    """Load ragi-specific thresholds and parameters"""
    config_path = Path(__file__).parent.parent / "config" / "ragi_thresholds.yaml"
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def search_tumkur_ragi_scenes(downloader, ragi_config):
    """Search for Sentinel-2 scenes over Tumkur ragi fields"""
    print("\n" + "="*70)
    print("SEARCHING FOR SENTINEL-2 DATA - TUMKUR RAGI REGION")
    print("="*70 + "\n")
    
    # Extract coordinates from config
    latitude = ragi_config['coordinates']['latitude']
    longitude = ragi_config['coordinates']['longitude']
    
    print(f"Study Area: {ragi_config['region']}")
    print(f"Coordinates: {latitude}°N, {longitude}°E")
    print(f"Season: {ragi_config['growth_season']}")
    print(f"MGRS Tiles: {', '.join(ragi_config['mgrs_tiles'])}")
    print()
    
    try:
        print("Searching for Sentinel-2 L2A products...")
        print("Date Range: June-October 2025 (Kharif season)")
        print("Cloud Cover: <15% (strict for monsoon region)")
        print()
        
        products = downloader.search_products(
            latitude=latitude,
            longitude=longitude,
            buffer_km=10,
            start_date="2025-06-01",
            end_date="2025-10-31",
            max_cloud_cover=15  # Strict threshold for Tumkur
        )
        
        if not products:
            print("⚠ No products found with <15% cloud cover")
            print("Trying with 25% threshold for demonstration...")
            products = downloader.search_products(
                latitude=latitude,
                longitude=longitude,
                buffer_km=10,
                start_date="2025-06-01",
                end_date="2025-10-31",
                max_cloud_cover=25
            )
        
        if products:
            print(f"✓ Found {len(products)} viable scenes\n")
            
            # Filter by MGRS tile
            tile_products = [
                p for p in products 
                if any(tile in p.get('Name', '') for tile in ragi_config['mgrs_tiles'])
            ]
            
            if tile_products:
                print(f"✓ {len(tile_products)} scenes match Tumkur MGRS tiles\n")
                products = tile_products[:5]  # Show top 5
            
            print("Available scenes (chronological order):")
            print("-" * 70)
            
            for i, product in enumerate(products, 1):
                name = product.get('Name', 'Unknown')
                product_date = product.get('ContentDate', {}).get('Start', 'N/A')[:10]
                product_id = product.get('Id', 'N/A')[:8]
                
                # Attempt to extract growth stage from date
                import datetime
                try:
                    pdate = datetime.datetime.strptime(product_date, '%Y-%m-%d')
                    doy = pdate.timetuple().tm_yday
                    if 152 <= doy <= 182:  # June
                        stage = "Early growth (0-30 DAS)"
                    elif 183 <= doy <= 213:  # July
                        stage = "Tillering (30-60 DAS)"
                    elif 214 <= doy <= 244:  # August
                        stage = "Panicle initiation (60-85 DAS)"
                    elif 245 <= doy <= 274:  # September
                        stage = "Anthesis (85-105 DAS)"
                    else:  # October
                        stage = "Grain filling (105-130 DAS)"
                except:
                    stage = "Unknown"
                
                print(f"\n{i}. {name[:60]}")
                print(f"   Date: {product_date}")
                print(f"   Growth Stage: {stage}")
                print(f"   ID: {product_id}...")
            
            print("\n" + "="*70)
            return products
        else:
            return []
            
    except Exception as e:
        logger.error(f"Error searching products: {e}")
        print(f"Error: {e}")
        return []


def classify_ragi_stress(indices, ragi_config):
    """Classify ragi stress using crop-specific thresholds"""
    stress_results = {}
    
    ndvi = indices['NDVI']
    ndre = indices['NDRE']
    gndvi = indices['GNDVI']
    
    # NDVI Classification
    ndvi_stressed = (ndvi > 0) & (ndvi < 0.60)
    ndvi_severe = (ndvi >= 0) & (ndvi <= 0.30)
    
    stress_results['NDVI'] = {
        'healthy_pixels': np.sum((ndvi >= 0.60) & (ndvi <= 1.0)),
        'stressed_pixels': np.sum(ndvi_stressed & ~ndvi_severe),
        'severe_pixels': np.sum(ndvi_severe),
        'severity_score': 100 * np.sum(ndvi_severe) / ndvi.size
    }
    
    # NDRE Classification (best for nutrient stress)
    ndre_stressed = (ndre > 0) & (ndre < 0.40)
    ndre_severe = (ndre >= 0) & (ndre <= 0.20)
    
    stress_results['NDRE'] = {
        'healthy_pixels': np.sum((ndre >= 0.40) & (ndre <= 1.0)),
        'stressed_pixels': np.sum(ndre_stressed & ~ndre_severe),
        'severe_pixels': np.sum(ndre_severe),
        'severity_score': 100 * np.sum(ndre_severe) / ndre.size
    }
    
    # GNDVI Classification
    gndvi_stressed = (gndvi > 0) & (gndvi < 0.50)
    gndvi_severe = (gndvi >= 0) & (gndvi <= 0.25)
    
    stress_results['GNDVI'] = {
        'healthy_pixels': np.sum((gndvi >= 0.50) & (gndvi <= 1.0)),
        'stressed_pixels': np.sum(gndvi_stressed & ~gndvi_severe),
        'severe_pixels': np.sum(gndvi_severe),
        'severity_score': 100 * np.sum(gndvi_severe) / gndvi.size
    }
    
    return stress_results


def diagnose_stress_type(stress_results, ragi_config):
    """Diagnose specific stress type based on index patterns"""
    print("\n" + "="*70)
    print("RAGI STRESS DIAGNOSIS - TUMKUR REGION")
    print("="*70 + "\n")
    
    ndvi_score = stress_results['NDVI']['severity_score']
    ndre_score = stress_results['NDRE']['severity_score']
    gndvi_score = stress_results['GNDVI']['severity_score']
    
    print("Stress Severity Scores (/100):")
    print(f"  NDVI:  {ndvi_score:.1f}  (Vegetation vigor)")
    print(f"  NDRE:  {ndre_score:.1f}  (Chlorophyll/Nutrient status)")
    print(f"  GNDVI: {gndvi_score:.1f}  (Green LA/Senescence)")
    print()
    
    # Diagnostic logic
    print("DIAGNOSTIC INTERPRETATION:")
    print("-" * 70)
    
    if ndvi_score < 20 and ndre_score < 20 and gndvi_score < 20:
        print("✓ HEALTHY CROP")
        print("  • Good vegetation vigor")
        print("  • Adequate chlorophyll and nutrients")
        print("  • No immediate stress detected")
        
    elif ndre_score > ndvi_score and gndvi_score > 0:
        print("⚠ NUTRIENT DEFICIENCY (N stress likely)")
        print("  • NDRE elevated vs NDVI suggests chlorophyll loss")
        print("  • Action: Apply split N fertilization or foliar spray")
        print("  • Timeline: Urgent (10-14 days to recovery)")
        
    elif ndvi_score > 30 and gndvi_score > 30 and ndre_score < 25:
        print("⚠ HEAT/DROUGHT STRESS")
        print("  • NDVI/GNDVI declining rapidly")
        print("  • Associated with > 35°C and low soil moisture")
        print("  • Action: Plan irrigation if possible, monitor yield")
        print("  • Critical Period: Booting to anthesis")
        
    elif 15 < ndvi_score < 35 and ndre_score < 20:
        print("⚠ EARLY-STAGE DROUGHT")
        print("  • Moderate NDVI decline with low NDRE")
        print("  • Suggests moisture stress with some nutrient availability")
        print("  • Action: Apply irrigation, increase monitoring frequency")
        print("  • Timeline: 5-7 days before severe impact")
        
    else:
        print("⚠ MIXED/MULTIPLE STRESSES")
        print(f"  • Combined effect: NDVI={ndvi_score:.0f}, NDRE={ndre_score:.0f}, GNDVI={gndvi_score:.0f}")
        print("  • Likely: Multiple stressors active (drought + nutrient)")
        print("  • Action: Recommend agronomist field visit")
    
    print()
    print("RECOMMENDATIONS:")
    print("-" * 70)
    print("1. Monitor every 5-7 days during critical growth stages")
    print("2. Cross-validate with soil moisture data and rainfall records")
    print("3. Conduct ground-truthing in identified stress patches")
    print("4. Alert triggers: Any index >25 in Aug-Sep (critical period)")
    print("5. Generate weekly reports during kharif season")
    print()


def generate_ragi_report(products, stress_results, ragi_config):
    """Generate a detailed ragi analysis report"""
    report_path = Path(__file__).parent.parent / "output" / "example5_ragi_analysis.txt"
    
    with open(report_path, 'w') as f:
        f.write("="*70 + "\n")
        f.write("RAGI (FINGER MILLET) STRESS DETECTION REPORT\n")
        f.write("="*70 + "\n\n")
        
        f.write(f"Region: {ragi_config['region']}\n")
        f.write(f"Season: {ragi_config['growth_season']}\n")
        f.write(f"Coordinates: {ragi_config['coordinates']['latitude']}°N, {ragi_config['coordinates']['longitude']}°E\n")
        f.write(f"MGRS Tiles: {', '.join(ragi_config['mgrs_tiles'])}\n\n")
        
        if products:
            f.write("AVAILABLE SENTINEL-2 SCENES:\n")
            f.write("-"*70 + "\n")
            for i, product in enumerate(products[:3], 1):
                name = product.get('Name', 'Unknown')
                date = product.get('ContentDate', {}).get('Start', 'N/A')[:10]
                f.write(f"{i}. {name}\n")
                f.write(f"   Date: {date}\n\n")
        
        f.write("STRESS CLASSIFICATION RESULTS:\n")
        f.write("-"*70 + "\n\n")
        
        for index, results in stress_results.items():
            f.write(f"{index} Analysis:\n")
            f.write(f"  Healthy Pixels:   {results['healthy_pixels']:,}\n")
            f.write(f"  Stressed Pixels:  {results['stressed_pixels']:,}\n")
            f.write(f"  Severe Pixels:    {results['severe_pixels']:,}\n")
            f.write(f"  Severity Score:   {results['severity_score']:.1f}/100\n\n")
        
        f.write("CRITICAL THRESHOLDS FOR RAGI:\n")
        f.write("-"*70 + "\n")
        f.write("Index | Healthy | Stressed | Severe | Application\n")
        f.write("-"*70 + "\n")
        f.write("NDVI  | >0.60   | 0.3-0.6  | <0.3   | Overall vigor\n")
        f.write("NDRE  | >0.40   | 0.2-0.4  | <0.2   | Nutrient/chlorophyll\n")
        f.write("GNDVI | >0.50   | 0.25-0.5 | <0.25  | Green leaf area\n\n")
        
        f.write("NEXT STEPS:\n")
        f.write("-"*70 + "\n")
        f.write("1. Download selected Sentinel-2 scene from Example 3\n")
        f.write("2. Process with Example 4 (complete pipeline)\n")
        f.write("3. Compare actual indices with thresholds in this report\n")
        f.write("4. Implement field actions based on stress diagnosis\n")
        f.write("5. Re-monitor every 5-7 days during critical periods\n")
    
    print(f"✓ Report saved: {report_path}")


def main():
    """Main example function"""
    print("\n" + "="*70)
    print("EXAMPLE 5: RAGI STRESS DETECTION - TUMKUR/KARNATAKA")
    print("="*70)
    
    # Load configuration
    ragi_config = load_ragi_config()
    
    # Load environment
    EnvironmentManager.load_env()
    
    try:
        # Get CDSE credentials
        client_id = os.getenv('CDSE_CLIENT_ID')
        client_secret = os.getenv('CDSE_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            print("\n⚠ CDSE credentials not configured")
            print("Please set CDSE_CLIENT_ID and CDSE_CLIENT_SECRET in .env file")
            return
        
        # Initialize downloader
        print("\nInitializing CDSE connection...")
        downloader = CDSEDownloader(client_id, client_secret, output_dir="data/raw")
        
        # Search for scenes
        products = search_tumkur_ragi_scenes(downloader, ragi_config)
        
        if not products:
            print("\n⚠ No suitable Sentinel-2 scenes found")
            print("Proceeding with demonstration using synthetic data...")
            
            # Use synthetic data for demonstration
            print("\nGenerating synthetic ragi stress scenario...")
            synthetic_bands = {
                'RED': np.random.normal(0.15, 0.05, (512, 512)),
                'GREEN': np.random.normal(0.20, 0.06, (512, 512)),
                'BLUE': np.random.normal(0.10, 0.04, (512, 512)),
                'NIR': np.random.normal(0.35, 0.08, (512, 512)),
                'RED_EDGE': np.random.normal(0.25, 0.07, (512, 512)),
            }
            
            # Clip to valid range
            for band in synthetic_bands:
                synthetic_bands[band] = np.clip(synthetic_bands[band], 0, 1)
            
            # Create stressed area
            synthetic_bands['NIR'][100:200, 100:200] *= 0.6
            synthetic_bands['RED_EDGE'][100:200, 100:200] *= 0.7
            
            calculator = IndicesCalculator()
            indices = calculator.calculate_all_indices(synthetic_bands)
        else:
            print("\n✓ Real Sentinel-2 scene ready for download")
            print("To process real data:")
            print("1. Uncomment download code in example3_download_sentinel.py")
            print("2. Extract bands using get_required_bands()")
            print("3. Calculate indices using IndicesCalculator")
            print("\nFor demo purposes, using synthetic data...")
            
            synthetic_bands = {
                'RED': np.random.normal(0.15, 0.05, (512, 512)),
                'GREEN': np.random.normal(0.20, 0.06, (512, 512)),
                'BLUE': np.random.normal(0.10, 0.04, (512, 512)),
                'NIR': np.random.normal(0.35, 0.08, (512, 512)),
                'RED_EDGE': np.random.normal(0.25, 0.07, (512, 512)),
            }
            
            for band in synthetic_bands:
                synthetic_bands[band] = np.clip(synthetic_bands[band], 0, 1)
            
            calculator = IndicesCalculator()
            indices = calculator.calculate_all_indices(synthetic_bands)
        
        # Classify ragi stress
        stress_results = classify_ragi_stress(indices, ragi_config)
        
        # Diagnose stress type
        diagnose_stress_type(stress_results, ragi_config)
        
        # Generate report
        generate_ragi_report(products, stress_results, ragi_config)
        
        # Visualize
        visualizer = Visualizer(output_dir="output")
        
        # Plot each index
        visualizer.plot_index(indices['NDVI'], 
                             title="NDVI - Vegetation Vigor",
                             save_path="output/example5_ragi_ndvi.png")
        visualizer.plot_index(indices['NDRE'],
                             title="NDRE - Chlorophyll/Nutrient Status",
                             save_path="output/example5_ragi_ndre.png")
        visualizer.plot_index(indices['GNDVI'],
                             title="GNDVI - Green Leaf Area",
                             save_path="output/example5_ragi_gndvi.png")
        
        print("✓ Visualizations saved:")
        print("  - output/example5_ragi_ndvi.png")
        print("  - output/example5_ragi_ndre.png")
        print("  - output/example5_ragi_gndvi.png")
        
        print("="*70)
        print("Ragi stress analysis complete!")
        print("Outputs saved to: output/example5_ragi_*")
        print("="*70 + "\n")
        
    except Exception as e:
        logger.error(f"Error in ragi analysis: {e}")
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()
