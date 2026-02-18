"""
Crop Stress Detection using Multispectral Indices
Author: Capstone Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Capstone Team"

# Lazy imports - only load when needed
def __getattr__(name):
    if name == 'SentinelDownloader':
        from .data_download import SentinelDownloader
        return SentinelDownloader
    elif name == 'IndicesCalculator':
        from .indices_calculator import IndicesCalculator
        return IndicesCalculator
    elif name == 'StressClassifier':
        from .stress_classifier import StressClassifier
        return StressClassifier
    elif name == 'Visualizer':
        from .visualizer import Visualizer
        return Visualizer
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")

__all__ = [
    'SentinelDownloader',
    'IndicesCalculator',
    'StressClassifier',
    'Visualizer'
]
