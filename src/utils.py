"""
Utilities Module
Helper functions for data processing and analysis
"""

import os
import json
import numpy as np
from pathlib import Path
from typing import Dict, List
import logging
from dotenv import load_dotenv
import yaml

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ConfigManager:
    """
    Load and manage configuration from YAML files
    """
    
    @staticmethod
    def load_config(config_path: str) -> Dict:
        """
        Load configuration from YAML file
        
        Args:
            config_path: Path to config.yaml
            
        Returns:
            Configuration dictionary
        """
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Loaded configuration from {config_path}")
        return config
    
    @staticmethod
    def get_band_number(band_name: str, config: Dict) -> int:
        """
        Get Sentinel-2 band number from band name
        
        Args:
            band_name: Band name (e.g., 'RED', 'NIR')
            config: Configuration dictionary
            
        Returns:
            Band number
        """
        band_mapping = config['sentinel2_bands']
        band_id_map = {v: k for k, v in band_mapping.items()}
        
        for band_id, band_num in band_mapping.items():
            if band_id.lower() == band_name.lower():
                return band_num
        
        raise ValueError(f"Band {band_name} not found in configuration")


class EnvironmentManager:
    """
    Manage environment variables for credentials
    """
    
    @staticmethod
    def load_env(env_file: str = ".env") -> None:
        """
        Load environment variables from .env file
        
        Args:
            env_file: Path to .env file
        """
        if os.path.exists(env_file):
            load_dotenv(env_file)
            logger.info(f"Loaded environment from {env_file}")
        else:
            logger.warning(f"Environment file {env_file} not found")
    
    @staticmethod
    def get_sentinel_credentials() -> tuple:
        """
        Get Sentinel-2 credentials from environment
        
        Returns:
            Tuple of (username, password)
        """
        username = os.getenv('SENTINEL_USERNAME')
        password = os.getenv('SENTINEL_PASSWORD')
        
        if not username or not password:
            raise ValueError("SENTINEL_USERNAME or SENTINEL_PASSWORD not set in environment")
        
        return username, password
    
    @staticmethod
    def get_study_area() -> Dict:
        """
        Get study area parameters from environment
        
        Returns:
            Dictionary with latitude, longitude, buffer_km
        """
        return {
            'name': os.getenv('STUDY_AREA_NAME', 'Study Area'),
            'latitude': float(os.getenv('LATITUDE', 28.7041)),
            'longitude': float(os.getenv('LONGITUDE', 77.1025)),
            'buffer_km': float(os.getenv('BUFFER_KM', 5))
        }


class FileManager:
    """
    Manage file operations and paths
    """
    
    @staticmethod
    def ensure_directory(directory: str) -> Path:
        """
        Ensure directory exists, create if not
        
        Args:
            directory: Directory path
            
        Returns:
            Path object
        """
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def list_tif_files(directory: str) -> List[str]:
        """
        List all GeoTIFF files in directory
        
        Args:
            directory: Directory path
            
        Returns:
            List of file paths
        """
        path = Path(directory)
        return [str(f) for f in path.glob("*.tif")]
    
    @staticmethod
    def save_json(data: Dict, filepath: str) -> None:
        """
        Save dictionary as JSON file
        
        Args:
            data: Dictionary to save
            filepath: Output file path
        """
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
        logger.info(f"Saved JSON to {filepath}")
    
    @staticmethod
    def load_json(filepath: str) -> Dict:
        """
        Load JSON file
        
        Args:
            filepath: Input file path
            
        Returns:
            Dictionary from JSON
        """
        with open(filepath, 'r') as f:
            data = json.load(f)
        logger.info(f"Loaded JSON from {filepath}")
        return data


class ArrayUtils:
    """
    Utility functions for array operations
    """
    
    @staticmethod
    def percentile_stretch(array: np.ndarray, 
                          min_percentile: float = 2,
                          max_percentile: float = 98) -> np.ndarray:
        """
        Stretch array values using percentile stretching
        
        Args:
            array: Input array
            min_percentile: Lower percentile cutoff
            max_percentile: Upper percentile cutoff
            
        Returns:
            Stretched array
        """
        valid_data = array[~np.isnan(array)]
        
        min_val = np.percentile(valid_data, min_percentile)
        max_val = np.percentile(valid_data, max_percentile)
        
        stretched = (array - min_val) / (max_val - min_val)
        stretched = np.clip(stretched, 0, 1)
        
        return stretched
    
    @staticmethod
    def apply_smoothing(array: np.ndarray, kernel_size: int = 3) -> np.ndarray:
        """
        Apply median smoothing to array
        
        Args:
            array: Input array
            kernel_size: Size of median filter kernel
            
        Returns:
            Smoothed array
        """
        from scipy.ndimage import median_filter
        
        smoothed = median_filter(array, size=kernel_size)
        logger.info(f"Applied median smoothing with kernel size {kernel_size}")
        
        return smoothed
    
    @staticmethod
    def create_mask_from_threshold(array: np.ndarray, 
                                  threshold: float) -> np.ndarray:
        """
        Create binary mask from threshold
        
        Args:
            array: Input array
            threshold: Threshold value
            
        Returns:
            Binary mask (True/False)
        """
        mask = array > threshold
        logger.info(f"Created mask with threshold {threshold}")
        logger.info(f"Mask coverage: {mask.sum() / mask.size * 100:.2f}%")
        
        return mask


class PerformanceMonitor:
    """
    Monitor processing performance
    """
    
    def __init__(self):
        """Initialize monitor"""
        import time
        self.start_time = time.time()
        self.checkpoints = {}
    
    def checkpoint(self, name: str) -> None:
        """
        Record a checkpoint
        
        Args:
            name: Checkpoint name
        """
        import time
        current_time = time.time()
        if name in self.checkpoints:
            elapsed = current_time - self.checkpoints[name]['time']
            logger.info(f"Checkpoint '{name}': {elapsed:.2f}s elapsed")
        else:
            self.checkpoints[name] = {'time': current_time}
    
    def summary(self) -> Dict:
        """
        Get performance summary
        
        Returns:
            Dictionary with timing information
        """
        import time
        total_time = time.time() - self.start_time
        
        summary = {
            'total_time': total_time,
            'checkpoints': self.checkpoints
        }
        
        logger.info(f"Total processing time: {total_time:.2f}s")
        return summary


# Example usage
if __name__ == "__main__":
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config("config/config.yaml")
    
    # Load environment
    env_manager = EnvironmentManager()
    env_manager.load_env()
    
    # Get credentials
    try:
        username, password = env_manager.get_sentinel_credentials()
        print(f"Loaded credentials for {username}")
    except ValueError as e:
        print(f"Error: {e}")
    
    # Get study area
    study_area = env_manager.get_study_area()
    print(f"Study area: {study_area}")
