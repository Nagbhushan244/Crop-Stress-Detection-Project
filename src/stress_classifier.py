"""
Stress Classifier Module
Classify and analyze crop stress from spectral indices
"""

import numpy as np
import logging
from typing import Dict, Tuple
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StressClassifier:
    """
    Classify crop stress levels based on spectral indices
    """
    
    STRESS_CATEGORIES = {
        0: ('Severe', (255, 0, 0)),      # Red
        1: ('Mild', (255, 165, 0)),      # Orange
        2: ('Healthy', (0, 255, 0)),     # Green
        3: ('No Data', (128, 128, 128))  # Gray
    }
    
    def __init__(self):
        """Initialize classifier"""
        self.config = None
    
    def get_statistics(self, 
                      index_array: np.ndarray,
                      classified_array: np.ndarray = None) -> Dict:
        """
        Get statistical information about index values
        
        Args:
            index_array: Index values (NDVI, NDRE, or GNDVI)
            classified_array: Optional classified array
            
        Returns:
            Dictionary of statistics
        """
        valid_mask = ~np.isnan(index_array)
        valid_data = index_array[valid_mask]
        
        stats = {
            'min': float(np.min(valid_data)),
            'max': float(np.max(valid_data)),
            'mean': float(np.mean(valid_data)),
            'median': float(np.median(valid_data)),
            'std': float(np.std(valid_data)),
            'q25': float(np.percentile(valid_data, 25)),
            'q75': float(np.percentile(valid_data, 75)),
            'total_pixels': int(valid_mask.sum()),
            'no_data_pixels': int((~valid_mask).sum())
        }
        
        if classified_array is not None:
            for category_id, (name, _) in self.STRESS_CATEGORIES.items():
                count = int((classified_array == category_id).sum())
                percentage = (count / valid_mask.sum() * 100) if valid_mask.sum() > 0 else 0
                stats[f'{name.lower()}_pixels'] = count
                stats[f'{name.lower()}_percentage'] = percentage
        
        return stats
    
    def classify_stress(self,
                       index_array: np.ndarray,
                       index_name: str = 'NDVI') -> np.ndarray:
        """
        Classify each pixel into stress categories based on index values
        
        Args:
            index_array: 2D array of spectral index values
            index_name: Name of the index (NDVI, NDRE, GNDVI, etc.)
            
        Returns:
            2D array with stress classifications (0=Severe, 1=Mild, 2=Healthy, 3=No Data)
        """
        logger.info(f"Classifying stress from {index_name}...")
        
        # Create output array
        classified = np.full_like(index_array, 3, dtype=np.int8)  # Default: no data
        
        # Create mask for valid data (not NaN, not inf)
        valid_mask = np.isfinite(index_array)
        
        # Get thresholds from config, with sensible defaults
        config = self.config or {}
        thresholds = config.get('stress_thresholds', {})
        
        # Define default thresholds for different indices
        index_lower = index_name.lower()
        if index_lower in thresholds:
            severe_threshold = thresholds[index_lower].get('severe', 0.2)
            mild_threshold = thresholds[index_lower].get('mild', 0.5)
        else:
            # Default thresholds based on typical index ranges
            if index_lower == 'ndvi':
                severe_threshold = 0.3  # Very low vegetation
                mild_threshold = 0.5    # Moderate vegetation
            elif index_lower == 'ndre':
                severe_threshold = 0.15
                mild_threshold = 0.35
            elif index_lower == 'gndvi':
                severe_threshold = 0.2
                mild_threshold = 0.45
            else:
                # Generic thresholds for unknown indices
                severe_threshold = 0.25
                mild_threshold = 0.5
        
        # Classify valid pixels
        valid_indices = np.where(valid_mask)
        values = index_array[valid_indices]
        
        # Assign categories based on thresholds
        # 0 = Severe (very low vegetation index)
        # 1 = Mild (moderate vegetation index)
        # 2 = Healthy (high vegetation index)
        classified[valid_indices] = np.where(
            values < severe_threshold,
            0,
            np.where(values < mild_threshold, 1, 2)
        )
        
        logger.info(f"Classification complete: {index_name}")
        logger.debug(f"  Severe pixels: {(classified[valid_mask] == 0).sum()}")
        logger.debug(f"  Mild pixels: {(classified[valid_mask] == 1).sum()}")
        logger.debug(f"  Healthy pixels: {(classified[valid_mask] == 2).sum()}")
        
        return classified

    def compare_indices(self, 
                       indices: Dict[str, np.ndarray],
                       classified_indices: Dict[str, np.ndarray]) -> Dict:
        """
        Compare stress classification across different indices
        
        Args:
            indices: Dictionary of calculated indices
            classified_indices: Dictionary of classified indices
            
        Returns:
            Comparison statistics
        """
        logger.info("Comparing stress across indices...")
        
        comparison = {}
        for index_name, data in indices.items():
            comparison[index_name] = self.get_statistics(
                data, 
                classified_indices.get(index_name)
            )
        
        return comparison
    
    def identify_hotspots(self,
                         classified_array: np.ndarray,
                         stress_level: int = 0,
                         min_area_pixels: int = 10) -> Tuple[np.ndarray, int]:
        """
        Identify contiguous regions of stress (hotspots)
        
        Args:
            classified_array: Classified stress array
            stress_level: Stress category to identify (0=severe, 1=mild)
            min_area_pixels: Minimum pixels to count as hotspot
            
        Returns:
            Hotspot mask and count of hotspots
        """
        from scipy import ndimage
        
        logger.info(f"Identifying {self.STRESS_CATEGORIES[stress_level][0]} hotspots...")
        
        # Create mask for specific stress level
        stress_mask = classified_array == stress_level
        
        # Label connected components
        labeled_array, num_features = ndimage.label(stress_mask)
        
        # Filter by area
        hotspot_mask = np.zeros_like(labeled_array, dtype=bool)
        valid_hotspots = 0
        
        for label_id in range(1, num_features + 1):
            region_size = (labeled_array == label_id).sum()
            if region_size >= min_area_pixels:
                hotspot_mask[labeled_array == label_id] = True
                valid_hotspots += 1
        
        logger.info(f"Found {valid_hotspots} hotspots with area >= {min_area_pixels} pixels")
        
        return hotspot_mask, valid_hotspots
    
    def generate_report(self, 
                       indices: Dict[str, np.ndarray],
                       classified_indices: Dict[str, np.ndarray]) -> str:
        """
        Generate text report of stress analysis
        
        Args:
            indices: Dictionary of indices
            classified_indices: Dictionary of classified indices
            
        Returns:
            Text report
        """
        report = "=" * 70 + "\n"
        report += "CROP STRESS DETECTION ANALYSIS REPORT\n"
        report += "=" * 70 + "\n\n"
        
        # Statistics for each index
        for index_name, index_data in indices.items():
            classified_data = classified_indices.get(index_name)
            stats = self.get_statistics(index_data, classified_data)
            
            report += f"\n{index_name} Analysis:\n"
            report += "-" * 50 + "\n"
            report += f"  Min Value:           {stats['min']:.4f}\n"
            report += f"  Max Value:           {stats['max']:.4f}\n"
            report += f"  Mean Value:          {stats['mean']:.4f}\n"
            report += f"  Std Deviation:       {stats['std']:.4f}\n"
            report += f"  Median:              {stats['median']:.4f}\n"
            report += f"  Q25/Q75:             {stats['q25']:.4f} / {stats['q75']:.4f}\n"
            report += f"  Total Pixels:        {stats['total_pixels']}\n"
            report += f"  No Data Pixels:      {stats['no_data_pixels']}\n"
            
            if classified_data is not None:
                report += f"\n  Stress Classification:\n"
                for category_id, (name, _) in self.STRESS_CATEGORIES.items():
                    if category_id < 3:  # Skip no_data for this section
                        pct = stats[f'{name.lower()}_percentage']
                        count = stats[f'{name.lower()}_pixels']
                        report += f"    {name:10s}: {count:6d} pixels ({pct:5.2f}%)\n"
        
        report += "\n" + "=" * 70 + "\n"
        return report
    
    def severity_score(self, 
                      classified_array: np.ndarray) -> float:
        """
        Calculate overall severity score (0-100)
        
        Args:
            classified_array: Classified stress array
            
        Returns:
            Severity score where 0=all healthy, 100=all severe
        """
        severe_count = (classified_array == 0).sum()
        mild_count = (classified_array == 1).sum()
        total_valid = severe_count + mild_count + (classified_array == 2).sum()
        
        if total_valid == 0:
            return 0.0
        
        # Weighted score: severe=100%, mild=50%
        score = (severe_count * 100 + mild_count * 50) / total_valid
        return float(score)


# Example usage
if __name__ == "__main__":
    classifier = StressClassifier()
    
    # Test with synthetic data
    test_ndvi = np.random.rand(256, 256) * 0.8
    test_classified = np.random.randint(0, 4, (256, 256))
    
    stats = classifier.get_statistics(test_ndvi, test_classified)
    print("Statistics:", stats)
    
    score = classifier.severity_score(test_classified)
    print(f"Overall Severity Score: {score:.1f}/100")
