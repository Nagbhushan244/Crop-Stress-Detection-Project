"""
Sentinel-2 Data Download Module
Downloads multispectral imagery from Copernicus Data Space Ecosystem (CDSE)
"""

import os
import json
import base64
from datetime import datetime
from pathlib import Path
from typing import Tuple, Optional, List, Dict
import logging

import numpy as np
import requests
from tqdm import tqdm
import rasterio
from shapely.geometry import box

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CDSEDownloader:
    """
    Download and process Sentinel-2 multispectral imagery from CDSE using OAuth
    """
    
    def __init__(self, client_id: str, client_secret: str, output_dir: str = "data/raw"):
        """
        Initialize CDSE OAuth connection
        
        Args:
            client_id: CDSE OAuth client ID
            client_secret: CDSE OAuth client secret
            output_dir: Directory to save downloaded files
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.access_token = None
        # CDSE API URLs
        self.api_url = os.getenv('CDSE_API_URL', "https://shapps.dataspace.copernicus.eu")
        # Correct OData endpoint for catalogue
        self.odata_url = "https://catalogue.dataspace.copernicus.eu/odata/v1"
        # Correct OAuth token endpoint for CDSE
        self.token_url = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
        
        # Authenticate
        self._authenticate()
        logger.info(f"✓ Initialized CDSE Downloader. Output directory: {self.output_dir}")
    
    def _authenticate(self) -> str:
        """
        Authenticate with CDSE using OAuth2
        
        Returns:
            Access token
        """
        auth_url = self.token_url
        
        # Prepare OAuth credentials
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {
            "grant_type": "client_credentials"
        }
        
        try:
            response = requests.post(auth_url, headers=headers, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data['access_token']
            
            logger.info("✓ CDSE OAuth authentication successful")
            return self.access_token
        
        except requests.exceptions.RequestException as e:
            logger.error(f"✗ CDSE authentication failed: {e}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """Get authorization headers with current access token"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def search_products(self, 
                       latitude: float,
                       longitude: float,
                       buffer_km: float,
                       start_date: str,
                       end_date: str,
                       max_cloud_cover: float = 20.0) -> List[Dict]:
        """
        Search for Sentinel-2 L2A products via CDSE
        
        Args:
            latitude: Center latitude of AOI
            longitude: Center longitude of AOI
            buffer_km: Buffer distance in km
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            max_cloud_cover: Maximum cloud coverage percentage
            
        Returns:
            List of found product dictionaries
        """
        try:
            # Create bounding box
            buffer_deg = buffer_km / 111.0
            min_lat = latitude - buffer_deg
            max_lat = latitude + buffer_deg
            min_lon = longitude - buffer_deg
            max_lon = longitude + buffer_deg
            
            logger.info(f"Searching CDSE for Sentinel-2 images...")
            logger.info(f"AOI: ({latitude}, {longitude}), Buffer: {buffer_km}km")
            logger.info(f"Date range: {start_date} to {end_date}")
            logger.info(f"Max cloud cover: {max_cloud_cover}%")
            
            # Build OData filter
            filter_str = (
                f"Collection/Name eq 'SENTINEL-2' and "
                f"((Attributes/OData.CSC.StringAttribute/any(att:att/Name eq 'productType' and "
                f"att/OData.CSC.StringAttribute/Value eq 'S2MSI2A')) and "
                f"(ContentDate/Start gt {start_date}T00:00:00.000Z) and "
                f"(ContentDate/Start lt {end_date}T23:59:59.999Z) and "
                f"(Attributes/OData.CSC.DoubleAttribute/any(att:att/Name eq 'cloudCover' and "
                f"att/OData.CSC.DoubleAttribute/Value le {max_cloud_cover})))"
            )
            
            # Query
            url = f"{self.odata_url}/Products"
            params = {
                "$filter": filter_str,
                "$count": True,
                "$top": 100
            }
            
            response = requests.get(url, params=params, headers=self._get_headers(), timeout=60)
            response.raise_for_status()
            
            data = response.json()
            products = data.get('value', [])
            
            logger.info(f"✓ Found {len(products)} products matching criteria")
            
            return products
        
        except requests.exceptions.RequestException as e:
            logger.error(f"✗ Error searching products: {e}")
            return []
    
    def download_product(self, 
                        product_id: str,
                        product_name: str) -> Optional[str]:
        """
        Download a single Sentinel-2 product
        
        Args:
            product_id: UUID of the product
            product_name: Name of the product
            
        Returns:
            Path to downloaded product
        """
        try:
            logger.info(f"Downloading: {product_name}")
            
            # Get download URL
            url = f"{self.odata_url}/Products('{product_id}')/$value"
            
            response = requests.get(url, headers=self._get_headers(), stream=True, timeout=300)
            response.raise_for_status()
            
            # Save file
            file_path = self.output_dir / f"{product_name}.zip"
            total_size = int(response.headers.get('content-length', 0))
            
            with open(file_path, 'wb') as f:
                with tqdm(total=total_size, unit='B', unit_scale=True, desc=product_name) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
            
            logger.info(f"✓ Downloaded: {file_path}")
            return str(file_path)
        
        except requests.exceptions.RequestException as e:
            logger.error(f"✗ Error downloading product: {e}")
            return None
    
    def extract_band(self,
                     product_path: str,
                     band_number: int = 4) -> Optional[np.ndarray]:
        """
        Extract specific band from downloaded Sentinel-2 product
        
        Args:
            product_path: Path to .zip or directory
            band_number: Band number (4=Red, 8=NIR, 5=Red Edge, 3=Green, etc.)
            
        Returns:
            2D numpy array of band data, or None if failed
        """
        try:
            logger.info(f"Extracting band {band_number} from {Path(product_path).name}...")
            
            # Find JP2 file for the band
            search_pattern = f"*_B{band_number:02d}_*m.jp2"
            
            product_dir = Path(product_path)
            if product_dir.is_file():
                # It's a zip, need to extract
                import zipfile
                with zipfile.ZipFile(product_path) as z:
                    files = z.namelist()
                    band_files = [f for f in files if f'_B{band_number:02d}_' in f and f.endswith('.jp2')]
                    if not band_files:
                        logger.warning(f"Band {band_number} not found in product")
                        return None
                    
                    # Extract and read
                    with z.open(band_files[0]) as src:
                        with rasterio.open(src) as dataset:
                            data = dataset.read(1)
            else:
                # It's a directory
                band_files = list(product_dir.glob(search_pattern))
                if not band_files:
                    logger.warning(f"Band {band_number} not found in product")
                    return None
                
                with rasterio.open(band_files[0]) as src:
                    data = src.read(1)
            
            logger.info(f"✓ Extracted band {band_number}: shape {data.shape}")
            return data.astype(np.float32)
        
        except Exception as e:
            logger.error(f"✗ Error extracting band: {e}")
            return None
    
    def get_required_bands(self, product_path: str) -> Dict[str, Optional[np.ndarray]]:
        """
        Extract all required bands from a product
        
        Args:
            product_path: Path to downloaded product
            
        Returns:
            Dictionary with band names as keys and arrays as values
        """
        band_mapping = {
            'RED': 4,      # Red band (10m)
            'GREEN': 3,    # Green band (10m)
            'BLUE': 2,     # Blue band (10m)
            'NIR': 8,      # NIR band (10m)
            'RED_EDGE': 5  # Red Edge band (20m)
        }
        
        bands = {}
        for band_name, band_num in band_mapping.items():
            data = self.extract_band(product_path, band_num)
            bands[band_name] = data
        
        return bands


class SentinelDownloader:
    """
    Legacy class for backward compatibility - now uses CDSE OAuth
    """
    
    def __init__(self, username: Optional[str] = None, 
                 password: Optional[str] = None,
                 client_id: Optional[str] = None,
                 client_secret: Optional[str] = None,
                 output_dir: str = "data/raw"):
        """
        Initialize with either legacy credentials or OAuth
        Prefers OAuth credentials if available
        
        Args:
            username: Legacy username (deprecated)
            password: Legacy password (deprecated)
            client_id: CDSE OAuth client ID
            client_secret: CDSE OAuth client secret
            output_dir: Output directory for downloads
        """
        # Use OAuth if available, otherwise fall back to legacy
        if client_id and client_secret:
            self.downloader = CDSEDownloader(client_id, client_secret, output_dir)
        else:
            logger.warning("OAuth credentials not provided. Please use CDSE_CLIENT_ID and CDSE_CLIENT_SECRET")
            if username and password:
                # Legacy: would need different implementation
                logger.error("Legacy authentication no longer supported. Use CDSE OAuth instead.")
                raise ValueError("CDSE OAuth credentials required")
            else:
                raise ValueError("No credentials provided. Set CDSE_CLIENT_ID and CDSE_CLIENT_SECRET")
    
    def search_products(self, *args, **kwargs):
        return self.downloader.search_products(*args, **kwargs)
    
    def download_product(self, *args, **kwargs):
        return self.downloader.download_product(*args, **kwargs)
    
    def extract_band(self, *args, **kwargs):
        return self.downloader.extract_band(*args, **kwargs)


if __name__ == "__main__":
    # Example usage
    client_id = os.getenv('CDSE_CLIENT_ID')
    client_secret = os.getenv('CDSE_CLIENT_SECRET')
    
    if client_id and client_secret:
        downloader = CDSEDownloader(client_id, client_secret)
        
        # Search for products
        products = downloader.search_products(
            latitude=28.7041,
            longitude=77.1025,
            buffer_km=5,
            start_date='2024-01-01',
            end_date='2024-01-31',
            max_cloud_cover=20
        )
        
        if products:
            print(f"✓ Found {len(products)} products")
            for p in products[:3]:
                print(f"  - {p.get('Name', 'Unknown')}")
    else:
        print("✗ Please set CDSE_CLIENT_ID and CDSE_CLIENT_SECRET environment variables")
