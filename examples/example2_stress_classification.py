"""
Example 2: Stress Classification
Demonstrates stress classification and severity assessment
"""

import numpy as np
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.indices_calculator import IndicesCalculator
from src.stress_classifier import StressClassifier
from src.visualizer import Visualizer


def create_stress_scenario(height=512, width=512):
    """
    Create synthetic data with simulated crop stress patterns
    """
    print("Creating stress scenario...")
    
    # Create base vegetation pattern
    y, x = np.ogrid[:height, :width]
    
    # Healthy field region
    cy, cx = height//2, width//4
    dist = np.sqrt((y - cy)**2 + (x - cx)**2)
    healthy = np.exp(-(dist**2) / (150**2))
    
    # Drought stress region (lower NDVI)
    cy, cx = height//2, 3*width//4
    dist = np.sqrt((y - cy)**2 + (x - cx)**2)
    drought = 0.5 * np.exp(-(dist**2) / (120**2))
    
    vegetation = healthy + drought
    vegetation = np.clip(vegetation, 0, 1)
    
    # Generate bands
    red = 1500 - 800 * vegetation + np.random.randn(height, width) * 30
    nir = 2000 + 1200 * vegetation + np.random.randn(height, width) * 30
    red_edge = 1200 + 900 * vegetation + np.random.randn(height, width) * 30
    green = 1000 - 200 * vegetation + np.random.randn(height, width) * 30
    
    return {
        'RED': np.clip(red, 0, 3000),
        'NIR': np.clip(nir, 0, 3000),
        'RED_EDGE': np.clip(red_edge, 0, 3000),
        'GREEN': np.clip(green, 0, 3000)
    }


def main():
    """Main example function"""
    print("\n" + "="*60)
    print("Example 2: Stress Classification")
    print("="*60 + "\n")
    
    # Create stress scenario
    bands = create_stress_scenario()
    
    # Initialize components
    calculator = IndicesCalculator(output_dir="output")
    classifier = StressClassifier()
    visualizer = Visualizer(output_dir="output")
    
    # Calculate indices
    print("\nCalculating indices...")
    indices = calculator.calculate_all_indices(bands)
    
    # Classify stress
    print("\nClassifying stress...")
    classifications = {}
    for name, data in indices.items():
        classifications[name] = classifier.classify_stress(data, name)
    
    # Generate report
    print("\nGenerating report...")
    report = classifier.generate_report(indices, classifications)
    print(report)
    
    # Save report
    with open("output/example2_report.txt", 'w') as f:
        f.write(report)
    
    # Visualize
    print("\nGenerating visualizations...")
    visualizer.plot_comparison(indices, save_path="output/example2_indices.png")
    
    for name, classified_data in classifications.items():
        visualizer.plot_classification(
            classified_data,
            title=f"{name} Stress Classification",
            save_path=f"output/example2_{name}_classification.png"
        )
    
    # Calculate severity scores
    print("\nStress Severity Scores:")
    for name, classified_data in classifications.items():
        score = classifier.severity_score(classified_data)
        print(f"  {name}: {score:.1f}/100")
    
    print("\nOutputs saved to output/example2_*")
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
