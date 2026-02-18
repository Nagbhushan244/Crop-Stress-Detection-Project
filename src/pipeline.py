"""
Main Pipeline for Crop Stress Detection
Orchestrates the entire workflow
"""

import logging
from pathlib import Path
from typing import Dict, Optional

from src.data_download import SentinelDownloader
from src.indices_calculator import IndicesCalculator
from src.stress_classifier import StressClassifier
from src.visualizer import Visualizer
from src.utils import EnvironmentManager, ConfigManager, FileManager, PerformanceMonitor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CropStressPipeline:
    """
    Complete pipeline for crop stress detection
    """
    
    def __init__(self, config_path: str = "config/config.yaml", env_file: str = ".env"):
        """
        Initialize pipeline
        
        Args:
            config_path: Path to configuration file
            env_file: Path to environment file
        """
        # Load configuration
        self.config = ConfigManager.load_config(config_path)
        
        # Load environment
        EnvironmentManager.load_env(env_file)
        
        # Initialize components
        self.downloader = None
        self.calculator = IndicesCalculator(
            output_dir=self.config['output'].get('output_dir', 'data/processed')
        )
        self.classifier = StressClassifier()
        self.visualizer = Visualizer(
            output_dir=self.config['output'].get('visualization_dir', 'output')
        )
        
        # Performance monitoring
        self.monitor = PerformanceMonitor()
        
        logger.info("Pipeline initialized")
    
    def setup_downloader(self) -> None:
        """Initialize data downloader with credentials"""
        try:
            username, password = EnvironmentManager.get_sentinel_credentials()
            self.downloader = SentinelDownloader(
                username=username,
                password=password,
                output_dir=self.config['data'].get('output_dir', 'data/raw')
            )
            logger.info("Downloader initialized")
        except ValueError as e:
            logger.error(f"Failed to initialize downloader: {e}")
            raise
    
    def download_sentinel_data(self,
                              latitude: Optional[float] = None,
                              longitude: Optional[float] = None,
                              buffer_km: Optional[float] = None,
                              start_date: Optional[str] = None,
                              end_date: Optional[str] = None,
                              limit: int = 3) -> list:
        """
        Download Sentinel-2 data
        
        Args:
            latitude: Center latitude (uses config if None)
            longitude: Center longitude (uses config if None)
            buffer_km: Buffer in km (uses config if None)
            start_date: Start date (uses config if None)
            end_date: End date (uses config if None)
            limit: Max products to download
            
        Returns:
            List of downloaded product paths
        """
        if self.downloader is None:
            self.setup_downloader()
        
        # Use config values as fallback
        study_area = self.config['study_area']
        latitude = latitude or study_area['latitude']
        longitude = longitude or study_area['longitude']
        buffer_km = buffer_km or study_area['buffer_km']
        start_date = start_date or self.config['data']['start_date']
        end_date = end_date or self.config['data']['end_date']
        
        self.monitor.checkpoint('download_start')
        
        logger.info(f"Downloading Sentinel-2 data...")
        logger.info(f"Location: ({latitude}, {longitude})")
        logger.info(f"Date range: {start_date} to {end_date}")
        
        products = self.downloader.batch_download(
            latitude=latitude,
            longitude=longitude,
            buffer_km=buffer_km,
            start_date=start_date,
            end_date=end_date,
            max_cloud_cover=self.config['data']['max_cloud_cover'],
            limit=limit
        )
        
        self.monitor.checkpoint('download_end')
        return products
    
    def process_indices(self, bands: Dict) -> Dict:
        """
        Calculate spectral indices
        
        Args:
            bands: Dictionary of band arrays
            
        Returns:
            Dictionary of calculated indices
        """
        self.monitor.checkpoint('indices_start')
        
        logger.info("Calculating spectral indices...")
        indices = self.calculator.calculate_all_indices(bands)
        
        self.monitor.checkpoint('indices_end')
        return indices
    
    def classify_stress(self, indices: Dict) -> Dict:
        """
        Classify crop stress
        
        Args:
            indices: Dictionary of indices
            
        Returns:
            Dictionary of classifications
        """
        self.monitor.checkpoint('classification_start')
        
        logger.info("Classifying crop stress...")
        classifications = {}
        
        for index_name, index_data in indices.items():
            classifications[index_name] = self.classifier.classify_stress(
                index_data, index_name
            )
        
        self.monitor.checkpoint('classification_end')
        return classifications
    
    def generate_report(self, 
                       indices: Dict,
                       classifications: Dict) -> str:
        """
        Generate analysis report
        
        Args:
            indices: Dictionary of indices
            classifications: Dictionary of classifications
            
        Returns:
            Report text
        """
        logger.info("Generating report...")
        report = self.classifier.generate_report(indices, classifications)
        
        # Save report
        report_path = Path("output") / "analysis_report.txt"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with open(report_path, 'w') as f:
            f.write(report)
        
        logger.info(f"Report saved to {report_path}")
        return report
    
    def visualize_results(self,
                         rgb: np.ndarray = None,
                         indices: Dict = None,
                         classifications: Dict = None) -> None:
        """
        Create visualizations
        
        Args:
            rgb: RGB composite image
            indices: Dictionary of indices
            classifications: Dictionary of classifications
        """
        self.monitor.checkpoint('visualization_start')
        
        logger.info("Creating visualizations...")
        
        # Individual plots
        if indices:
            for name, data in indices.items():
                self.visualizer.plot_index(
                    data,
                    title=f"{name} Index",
                    save_path=f"output/{name}_index.png"
                )
                
                self.visualizer.plot_histogram(
                    data,
                    title=f"{name} Distribution",
                    save_path=f"output/{name}_histogram.png"
                )
        
        if classifications:
            for name, data in classifications.items():
                self.visualizer.plot_classification(
                    data,
                    title=f"{name} Stress Classification",
                    save_path=f"output/{name}_classification.png"
                )
        
        # Comparison plots
        if indices:
            self.visualizer.plot_comparison(
                indices,
                save_path="output/indices_comparison.png"
            )
        
        # Dashboard
        if rgb is not None and indices and classifications:
            self.visualizer.create_dashboard(
                rgb, indices, classifications,
                save_path="output/dashboard.png"
            )
        
        self.monitor.checkpoint('visualization_end')
    
    def run_full_pipeline(self,
                         product_path: str = None,
                         rgb: np.ndarray = None) -> Dict:
        """
        Run complete pipeline
        
        Args:
            product_path: Path to SAFE product directory (if already downloaded)
            rgb: RGB composite (if already created)
            
        Returns:
            Results dictionary
        """
        logger.info("Starting full pipeline...")
        
        results = {
            'indices': None,
            'classifications': None,
            'report': None,
            'monitor': None
        }
        
        try:
            # Download data (if needed)
            if product_path is None:
                products = self.download_sentinel_data()
                if products:
                    product_path = products[0]
            
            if product_path:
                # Extract bands
                logger.info("Extracting bands...")
                bands = self.downloader.get_required_bands(product_path)
                
                # Calculate indices
                indices = self.process_indices(bands)
                results['indices'] = indices
                
                # Classify stress
                classifications = self.classify_stress(indices)
                results['classifications'] = classifications
                
                # Generate report
                report = self.generate_report(indices, classifications)
                results['report'] = report
                
                # Visualize
                if rgb is None:
                    rgb = self.calculator.create_rgb_composite(bands)
                
                self.visualize_results(rgb, indices, classifications)
                
                logger.info("Pipeline completed successfully!")
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            raise
        
        finally:
            results['monitor'] = self.monitor.summary()
        
        return results


# Example usage
if __name__ == "__main__":
    import numpy as np
    
    # Initialize pipeline
    pipeline = CropStressPipeline()
    
    # Run pipeline
    # results = pipeline.run_full_pipeline()
    
    print("Pipeline ready. Use pipeline.run_full_pipeline() to start processing.")
