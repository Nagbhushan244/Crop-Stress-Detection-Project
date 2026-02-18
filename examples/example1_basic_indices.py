"""
Example 1: Basic Indices Calculation
Demonstrates how to calculate NDVI, NDRE, GNDVI from sample data
"""

import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.indices_calculator import IndicesCalculator
from src.visualizer import Visualizer


def create_synthetic_bands(height=512, width=512):
    """
    Create synthetic multispectral bands for testing
    Simulates realistic vegetation patterns
    """
    print("Creating synthetic bands...")
    
    # Create base pattern (Gaussian blobs)
    y, x = np.ogrid[:height, :width]
    
    # Three vegetation patches
    patches = [
        {'center': (height//4, width//4), 'strength': 0.7},
        {'center': (height//2, width//2), 'strength': 0.5},
        {'center': (3*height//4, 3*width//4), 'strength': 0.3},
    ]
    
    vegetation_map = np.zeros((height, width))
    for patch in patches:
        cy, cx = patch['center']
        dist = np.sqrt((y - cy)**2 + (x - cx)**2)
        vegetation_map += patch['strength'] * np.exp(-(dist**2) / (100**2))
    
    vegetation_map = np.clip(vegetation_map, 0, 1)
    
    # Create bands based on vegetation
    # Healthy vegetation: high NIR, low RED
    red = 1000 + 500 * (1 - vegetation_map) + np.random.randn(height, width) * 50
    nir = 2500 + 1000 * vegetation_map + np.random.randn(height, width) * 50
    red_edge = 1500 + 800 * vegetation_map + np.random.randn(height, width) * 50
    green = 1200 + 300 * (1 - vegetation_map) + np.random.randn(height, width) * 50
    blue = 800 + 200 * (1 - vegetation_map) + np.random.randn(height, width) * 50
    
    return {
        'RED': np.clip(red, 0, 3000),
        'NIR': np.clip(nir, 0, 3000),
        'RED_EDGE': np.clip(red_edge, 0, 3000),
        'GREEN': np.clip(green, 0, 3000),
        'BLUE': np.clip(blue, 0, 3000)
    }


def main():
    """Main example function"""
    print("\n" + "="*60)
    print("Example 1: Basic Indices Calculation")
    print("="*60 + "\n")
    
    # Create synthetic bands
    bands = create_synthetic_bands()
    
    # Initialize calculator and visualizer
    calculator = IndicesCalculator(output_dir="output")
    visualizer = Visualizer(output_dir="output")
    
    # Calculate indices
    print("\nCalculating indices...")
    indices = calculator.calculate_all_indices(bands)
    
    # Create RGB composite
    print("\nCreating RGB composite...")
    rgb = calculator.create_rgb_composite(bands, 'RED', 'GREEN', 'BLUE')
    
    # Plot results
    print("\nGenerating visualizations...")
    visualizer.plot_rgb_composite(rgb, save_path="output/example1_rgb.png")
    visualizer.plot_comparison(indices, save_path="output/example1_indices.png")
    
    # Get statistics
    for name, data in indices.items():
        stats = {
            'min': np.nanmin(data),
            'max': np.nanmax(data),
            'mean': np.nanmean(data),
            'std': np.nanstd(data)
        }
        print(f"\n{name} Statistics:")
        print(f"  Min:  {stats['min']:.4f}")
        print(f"  Max:  {stats['max']:.4f}")
        print(f"  Mean: {stats['mean']:.4f}")
        print(f"  Std:  {stats['std']:.4f}")
    
    print("\nOutputs saved to output/example1_*.png")
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
