"""
Spectral Indices Calculator Module
Computes NDVI, NDRE, and GNDVI from multispectral imagery
"""

import numpy as np
import rasterio
from rasterio.transform import Affine
from pathlib import Path
from typing import Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IndicesCalculator:
    """
    Calculate spectral vegetation indices from multispectral data
    """
    
    def __init__(self, output_dir: str = "data/processed"):
        """
        Initialize calculator
        
        Args:
            output_dir: Directory to save calculated indices
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def normalize_index(array: np.ndarray, min_val: float = -1.0, max_val: float = 1.0) -> np.ndarray:
        """
        Normalize array to specified range
        
        Args:
            array: Input array
            min_val: Minimum value for normalization
            max_val: Maximum value for normalization
            
        Returns:
            Normalized array
        """
        array = np.clip(array, min_val, max_val)
        return (array - min_val) / (max_val - min_val)
    
    def calculate_ndvi(self, 
                      red: np.ndarray, 
                      nir: np.ndarray,
                      mask: np.ndarray = None) -> np.ndarray:
        """
        Calculate Normalized Difference Vegetation Index (NDVI)
        
        NDVI = (NIR - RED) / (NIR + RED)
        
        Args:
            red: Red band (Band 4)
            nir: Near-infrared band (Band 8)
            mask: Optional mask for water/cloud pixels
            
        Returns:
            NDVI array
        """
        logger.info("Calculating NDVI...")
        
        red = red.astype(np.float32)
        nir = nir.astype(np.float32)
        
        # Avoid division by zero
        denominator = nir + red
        ndvi = np.zeros_like(red)
        
        valid_mask = denominator != 0
        ndvi[valid_mask] = (nir[valid_mask] - red[valid_mask]) / denominator[valid_mask]
        
        if mask is not None:
            ndvi[~mask] = np.nan
        
        logger.info(f"NDVI range: {np.nanmin(ndvi):.3f} to {np.nanmax(ndvi):.3f}")
        return ndvi
    
    def calculate_ndre(self, 
                       red_edge: np.ndarray, 
                       nir: np.ndarray,
                       mask: np.ndarray = None) -> np.ndarray:
        """
        Calculate Normalized Difference Red Edge Index (NDRE)
        
        NDRE = (NIR - RED_EDGE) / (NIR + RED_EDGE)
        
        Better for detecting early crop stress (more sensitive to chlorophyll)
        
        Args:
            red_edge: Red edge band (Band 5)
            nir: Near-infrared band (Band 8)
            mask: Optional mask for water/cloud pixels
            
        Returns:
            NDRE array
        """
        logger.info("Calculating NDRE...")
        
        red_edge = red_edge.astype(np.float32)
        nir = nir.astype(np.float32)
        
        denominator = nir + red_edge
        ndre = np.zeros_like(red_edge)
        
        valid_mask = denominator != 0
        ndre[valid_mask] = (nir[valid_mask] - red_edge[valid_mask]) / denominator[valid_mask]
        
        if mask is not None:
            ndre[~mask] = np.nan
        
        logger.info(f"NDRE range: {np.nanmin(ndre):.3f} to {np.nanmax(ndre):.3f}")
        return ndre
    
    def calculate_gndvi(self, 
                        green: np.ndarray, 
                        nir: np.ndarray,
                        mask: np.ndarray = None) -> np.ndarray:
        """
        Calculate Green Normalized Difference Vegetation Index (GNDVI)
        
        GNDVI = (NIR - GREEN) / (NIR + GREEN)
        
        Better for high biomass crops
        
        Args:
            green: Green band (Band 3)
            nir: Near-infrared band (Band 8)
            mask: Optional mask for water/cloud pixels
            
        Returns:
            GNDVI array
        """
        logger.info("Calculating GNDVI...")
        
        green = green.astype(np.float32)
        nir = nir.astype(np.float32)
        
        denominator = nir + green
        gndvi = np.zeros_like(green)
        
        valid_mask = denominator != 0
        gndvi[valid_mask] = (nir[valid_mask] - green[valid_mask]) / denominator[valid_mask]
        
        if mask is not None:
            gndvi[~mask] = np.nan
        
        logger.info(f"GNDVI range: {np.nanmin(gndvi):.3f} to {np.nanmax(gndvi):.3f}")
        return gndvi
    
    def calculate_all_indices(self, bands: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
        """
        Calculate all three indices at once
        
        Args:
            bands: Dictionary with keys 'RED', 'NIR', 'RED_EDGE', 'GREEN'
            
        Returns:
            Dictionary with 'NDVI', 'NDRE', 'GNDVI'
        """
        indices = {}
        
        if 'RED' in bands and 'NIR' in bands:
            indices['NDVI'] = self.calculate_ndvi(bands['RED'], bands['NIR'])
        
        if 'RED_EDGE' in bands and 'NIR' in bands:
            indices['NDRE'] = self.calculate_ndre(bands['RED_EDGE'], bands['NIR'])
        
        if 'GREEN' in bands and 'NIR' in bands:
            indices['GNDVI'] = self.calculate_gndvi(bands['GREEN'], bands['NIR'])
        
        return indices
    
    def classify_stress(self, 
                        index_array: np.ndarray,
                        index_name: str = "NDVI") -> np.ndarray:
        """
        Classify pixels into stress categories based on index value
        
        Args:
            index_array: Index values
            index_name: Name of index (NDVI, NDRE, GNDVI)
            
        Returns:
            Classification array (0=severe, 1=mild, 2=healthy, 3=no_data)
        """
        logger.info(f"Classifying stress using {index_name}...")
        
        # Define thresholds for different indices
        thresholds = {
            'NDVI': {'severe': 0.3, 'mild': 0.4},
            'NDRE': {'severe': 0.2, 'mild': 0.3},
            'GNDVI': {'severe': 0.25, 'mild': 0.35}
        }
        
        threshold = thresholds.get(index_name, thresholds['NDVI'])
        
        # Create classification array
        classified = np.full_like(index_array, 3, dtype=np.int8)  # 3 = no data
        
        # Valid pixels
        valid_mask = ~np.isnan(index_array)
        
        # Severe stress: index < lower threshold
        classified[valid_mask & (index_array < threshold['severe'])] = 0
        
        # Mild stress: threshold['severe'] <= index < threshold['mild']
        classified[valid_mask & (index_array >= threshold['severe']) & 
                  (index_array < threshold['mild'])] = 1
        
        # Healthy: index >= threshold['mild']
        classified[valid_mask & (index_array >= threshold['mild'])] = 2
        
        # Count pixels in each category
        unique, counts = np.unique(classified, return_counts=True)
        logger.info(f"Stress Classification for {index_name}:")
        for val, count in zip(unique, counts):
            labels = ['Severe', 'Mild', 'Healthy', 'No Data']
            logger.info(f"  {labels[val]}: {count} pixels")
        
        return classified
    
    def save_indices_to_geotiff(self,
                               indices: Dict[str, np.ndarray],
                               output_prefix: str = "indices",
                               transform: Affine = None,
                               crs: str = None) -> None:
        """
        Save calculated indices as GeoTIFF files
        
        Args:
            indices: Dictionary of index arrays
            output_prefix: Prefix for output files
            transform: Rasterio transform
            crs: Coordinate reference system
        """
        for index_name, data in indices.items():
            output_path = self.output_dir / f"{output_prefix}_{index_name}.tif"
            
            logger.info(f"Saving {index_name} to {output_path}...")
            
            with rasterio.open(
                output_path,
                'w',
                driver='GTiff',
                height=data.shape[0],
                width=data.shape[1],
                count=1,
                dtype=data.dtype,
                crs=crs,
                transform=transform,
                compress='lzw'
            ) as dst:
                dst.write(data, 1)
            
            logger.info(f"Saved: {output_path}")
    
    def create_rgb_composite(self, 
                            bands: Dict[str, np.ndarray],
                            red_band: str = 'RED',
                            green_band: str = 'GREEN',
                            blue_band: str = 'BLUE') -> np.ndarray:
        """
        Create RGB composite for visualization
        
        Args:
            bands: Dictionary of band arrays
            red_band: Which band to use for red
            green_band: Which band to use for green
            blue_band: Which band to use for blue
            
        Returns:
            RGB array (H x W x 3)
        """
        # Normalize each band to 0-255
        def normalize_band(band):
            band_min = np.nanpercentile(band, 2)
            band_max = np.nanpercentile(band, 98)
            normalized = (band - band_min) / (band_max - band_min)
            return np.clip(normalized * 255, 0, 255).astype(np.uint8)
        
        rgb = np.dstack([
            normalize_band(bands[red_band]),
            normalize_band(bands[green_band]),
            normalize_band(bands[blue_band])
        ])
        
        logger.info(f"Created RGB composite: {rgb.shape}")
        return rgb


# Example usage
if __name__ == "__main__":
    calculator = IndicesCalculator()
    
    # Example: Create synthetic bands for testing
    height, width = 512, 512
    test_bands = {
        'RED': np.random.rand(height, width) * 3000,
        'NIR': np.random.rand(height, width) * 3000,
        'RED_EDGE': np.random.rand(height, width) * 3000,
        'GREEN': np.random.rand(height, width) * 3000,
        'BLUE': np.random.rand(height, width) * 3000,
    }
    
    # Calculate indices
    indices = calculator.calculate_all_indices(test_bands)
    
    # Classify stress
    for index_name, data in indices.items():
        stress_classification = calculator.classify_stress(data, index_name)
        print(f"{index_name} classification shape: {stress_classification.shape}")
