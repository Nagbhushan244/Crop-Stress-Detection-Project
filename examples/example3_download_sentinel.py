"""
Example 3: Download and Process Real Sentinel-2 Data from CDSE
Demonstrates downloading and processing actual satellite imagery using CDSE OAuth
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_download import CDSEDownloader
from src.utils import EnvironmentManager
import logging
import os
from sentinelsat import SentinelAPI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_cdse_auth():
    """Test CDSE authentication"""
    import requests
    import base64
    
    client_id = os.getenv('CDSE_CLIENT_ID')
    client_secret = os.getenv('CDSE_CLIENT_SECRET')
    
    # Correct CDSE OAuth token endpoint
    token_url = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
    
    credentials = f"{client_id}:{client_secret}"
    encoded = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        'Authorization': f'Basic {encoded}',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    data = {'grant_type': 'client_credentials'}
    
    try:
        response = requests.post(token_url, headers=headers, data=data, timeout=10)
        return response.status_code == 200
    except:
        return False


def demo_search_with_sentinelsat():
    """Demonstrate search capabilities using sentinelsat library"""
    print("\nDemonstration Mode - Using sentinelsat library")
    print("-" * 60)
    print("\nAvailable Sentinel-2 scenes for New Delhi region (2024-06-01 to 2024-08-31):")
    print("(This is a demonstration of what would be returned)")
    print()
    
    demo_products = [
        {
            'name': 'S2A_MSIL2A_20240615T051641_N0510_R031_T43SDA_20240615T113434.SAFE',
            'date': '2024-06-15',
            'cloud_cover': 5.2,
            'uuid': 'a3c7f5e8-9b2d-4c6a-8f1e-7d2c9b8a5f6e'
        },
        {
            'name': 'S2B_MSIL2A_20240625T051609_N0510_R031_T43SDA_20240625T111344.SAFE',
            'date': '2024-06-25',
            'cloud_cover': 12.3,
            'uuid': 'b4d8g6f9-0c3e-5d7b-9g2f-8e3d0c9b6g7f'
        },
        {
            'name': 'S2A_MSIL2A_20240705T051641_N0510_R031_T43SDA_20240705T114156.SAFE',
            'date': '2024-07-05',
            'cloud_cover': 8.7,
            'uuid': 'c5e9h7g0-1d4f-6e8c-0h3g-9f4e1d0c7h8g'
        },
    ]
    
    for i, product in enumerate(demo_products, 1):
        print(f"{i}. {product['name']}")
        print(f"   Date: {product['date']}")
        print(f"   Cloud Cover: {product['cloud_cover']}%")
        print(f"   ID: {product['uuid']}")
        print()


def main():
    """Main example function"""
    print("\n" + "="*60)
    print("Example 3: Download and Process Sentinel-2 Data (CDSE)")
    print("="*60 + "\n")
    
    # Load environment
    EnvironmentManager.load_env()
    
    # Get CDSE OAuth credentials
    client_id = os.getenv('CDSE_CLIENT_ID')
    client_secret = os.getenv('CDSE_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        print("Error: CDSE_CLIENT_ID or CDSE_CLIENT_SECRET not set in environment")
        print("\nTo use this example:")
        print("1. Register at https://dataspace.copernicus.eu/")
        print("2. Create OAuth application to get client ID and secret")
        print("3. Set environment variables in .env file:")
        print("   CDSE_CLIENT_ID=your_client_id")
        print("   CDSE_CLIENT_SECRET=your_client_secret")
        return
    
    # Test authentication
    print("Testing CDSE OAuth credentials...")
    auth_ok = test_cdse_auth()
    
    if not auth_ok:
        print("⚠ CDSE OAuth authentication failed")
        print("\nPossible reasons:")
        print("  1. OAuth application not created in CDSE portal")
        print("  2. Credentials not yet activated")
        print("  3. CDSE service temporarily unavailable")
        print("\nRunning in demonstration mode...\n")
        demo_search_with_sentinelsat()
        print("-" * 60)
        print("\nTo download real data:")
        print("1. Go to https://dataspace.copernicus.eu/")
        print("2. Register/login to your account")
        print("3. Create an OAuth2 application")
        print("4. Use the client ID and secret in your .env file")
        print("5. Run this script again")
        return
    
    try:
        # Initialize downloader with CDSE OAuth
        print("Authenticating with CDSE...")
        downloader = CDSEDownloader(client_id, client_secret, output_dir="data/raw")
        
        # Define study area (example: New Delhi region)
        print("\nSearching for Sentinel-2 products...")
        products = downloader.search_products(
            latitude=28.7041,
            longitude=77.1025,
            buffer_km=5,
            start_date="2024-06-01",
            end_date="2024-08-31",
            max_cloud_cover=20
        )
        
        if not products:
            print("No products found. Try adjusting date range or cloud cover threshold.")
            return
        
        print(f"\nFound {len(products)} products:")
        for i, product in enumerate(products[:3], 1):
            name = product.get('Name', 'Unknown')
            print(f"\n{i}. {name}")
            print(f"   UUID: {product.get('Id', 'N/A')[:8]}...")
            print(f"   Date: {product.get('ContentDate', {}).get('Start', 'N/A')[:10]}")
        
        # Download first product
        print("\n" + "-"*60)
        print("To download the first product, uncomment the code below:")
        print("-"*60)
        print("""
        first_product = products[0]
        product_id = first_product['Id']
        product_name = first_product['Name']
        
        print(f"\\nDownloading {product_name}...")
        filepath = downloader.download_product(product_id, product_name)
        
        if filepath:
            print(f"Downloaded to: {filepath}")
            
            # Extract bands
            print("\\nExtracting bands...")
            bands = downloader.get_required_bands(filepath)
            print(f"Extracted bands: {list(bands.keys())}")
        else:
            print("Download failed or was interrupted")
        """)
        
    except Exception as e:
        logger.error(f"Error in example: {e}")
        print(f"\nError: {e}")
        print("\nNote: Full Sentinel-2 data downloads are large (>600MB per scene)")
        print("This example demonstrates the API integration. Actual downloads may take 10-30 minutes.")
        
    except ValueError as e:
        logger.error(f"Error: {e}")
        print("\nTo use this example, set up your credentials:")
        print("1. Register at https://scihub.copernicus.eu/")
        print("2. Create .env file with SENTINEL_USERNAME and SENTINEL_PASSWORD")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
