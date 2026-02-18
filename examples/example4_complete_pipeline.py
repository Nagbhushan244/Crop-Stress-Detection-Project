"""
Example 4: Complete Pipeline
Full workflow from data preparation to reporting
"""

import numpy as np
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.indices_calculator import IndicesCalculator
from src.stress_classifier import StressClassifier
from src.visualizer import Visualizer
from src.utils import PerformanceMonitor


def create_realistic_field(height=512, width=512):
    """
    Create realistic field with varied stress zones
    """
    y, x = np.ogrid[:height, :width]
    
    # Multiple stress zones
    zones = [
        {'center': (100, 100), 'radius': 80, 'health': 0.9},      # Healthy
        {'center': (300, 150), 'radius': 100, 'health': 0.6},    # Moderate stress
        {'center': (150, 300), 'radius': 90, 'health': 0.3},     # Severe stress
        {'center': (350, 350), 'radius': 110, 'health': 0.75},   # Mild stress
    ]
    
    vegetation = np.zeros((height, width))
    for zone in zones:
        cy, cx = zone['center']
        dist = np.sqrt((y - cy)**2 + (x - cx)**2)
        vegetation += zone['health'] * np.exp(-(dist**2) / (zone['radius']**2))
    
    vegetation = np.clip(vegetation, 0, 1)
    
    # Generate bands
    red = 1500 - 700 * vegetation + np.random.randn(height, width) * 50
    nir = 2000 + 1200 * vegetation + np.random.randn(height, width) * 50
    red_edge = 1200 + 800 * vegetation + np.random.randn(height, width) * 50
    green = 1000 - 300 * vegetation + np.random.randn(height, width) * 50
    blue = 800 - 200 * vegetation + np.random.randn(height, width) * 50
    
    return {
        'RED': np.clip(red, 0, 3000),
        'NIR': np.clip(nir, 0, 3000),
        'RED_EDGE': np.clip(red_edge, 0, 3000),
        'GREEN': np.clip(green, 0, 3000),
        'BLUE': np.clip(blue, 0, 3000)
    }


def main():
    """Main example function"""
    print("\n" + "="*70)
    print("Example 4: Complete Analysis Pipeline")
    print("="*70 + "\n")
    
    # Performance monitoring
    monitor = PerformanceMonitor()
    
    # Step 1: Create synthetic data
    print("Step 1: Preparing data...")
    monitor.checkpoint('data_prep')
    bands = create_realistic_field()
    print(f"  Created {len(bands)} bands with shape {bands['RED'].shape}")
    
    # Step 2: Initialize components
    print("\nStep 2: Initializing components...")
    monitor.checkpoint('init_components')
    calculator = IndicesCalculator()
    classifier = StressClassifier()
    visualizer = Visualizer()
    
    # Step 3: Calculate indices
    print("\nStep 3: Calculating spectral indices...")
    monitor.checkpoint('calc_start')
    indices = calculator.calculate_all_indices(bands)
    print(f"  Calculated {len(indices)} indices: {list(indices.keys())}")
    
    # Step 4: Classify stress
    print("\nStep 4: Classifying crop stress...")
    monitor.checkpoint('class_start')
    classifications = {}
    for name, data in indices.items():
        classifications[name] = classifier.classify_stress(data, name)
    print(f"  Classified {len(classifications)} stress maps")
    
    # Step 5: Generate statistics
    print("\nStep 5: Generating analysis statistics...")
    monitor.checkpoint('stats_start')
    
    print("\nIndex Statistics:")
    print("-" * 70)
    print(f"{'Index':<10} {'Min':<12} {'Max':<12} {'Mean':<12} {'Std':<12}")
    print("-" * 70)
    
    for name, data in indices.items():
        stats = {
            'min': np.nanmin(data),
            'max': np.nanmax(data),
            'mean': np.nanmean(data),
            'std': np.nanstd(data)
        }
        print(f"{name:<10} {stats['min']:<12.4f} {stats['max']:<12.4f} "
              f"{stats['mean']:<12.4f} {stats['std']:<12.4f}")
    
    # Step 6: Generate comprehensive report
    print("\nStep 6: Generating comprehensive report...")
    monitor.checkpoint('report_start')
    report = classifier.generate_report(indices, classifications)
    print(report)
    
    # Step 7: Create visualizations
    print("Step 7: Creating visualizations...")
    monitor.checkpoint('viz_start')
    
    # Create RGB composite
    rgb = calculator.create_rgb_composite(bands)
    
    # Individual plots
    visualizer.plot_rgb_composite(rgb, save_path="output/example4_rgb.png")
    visualizer.plot_comparison(indices, save_path="output/example4_indices.png")
    
    for name, classified_data in classifications.items():
        visualizer.plot_classification(
            classified_data,
            title=f"{name} Stress Classification",
            save_path=f"output/example4_{name}_classification.png"
        )
        visualizer.plot_histogram(
            indices[name],
            title=f"{name} Value Distribution",
            save_path=f"output/example4_{name}_histogram.png"
        )
    
    # Create dashboard
    visualizer.create_dashboard(rgb, indices, classifications,
                               save_path="output/example4_dashboard.png")
    
    # Step 8: Save report
    print("\nStep 8: Saving outputs...")
    monitor.checkpoint('save_start')
    with open("output/example4_report.txt", 'w') as f:
        f.write(report)
    print("  Report saved to output/example4_report.txt")
    
    # Step 9: Performance summary
    print("\nStep 9: Performance Summary")
    print("-" * 70)
    perf = monitor.summary()
    print(f"Total processing time: {perf['total_time']:.2f} seconds")
    
    print("\nAll outputs saved to output/example4_*")
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
