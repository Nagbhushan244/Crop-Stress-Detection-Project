#!/usr/bin/env python3
"""
Minimal installation script - installs only essential packages for examples
Run: python install_minimal.py
"""

import subprocess
import sys

# Essential packages for examples
ESSENTIAL_PACKAGES = [
    'numpy==1.24.3',
    'pandas==2.0.3',
    'scipy==1.11.1',
    'matplotlib==3.7.2',
    'seaborn==0.12.2',
    'scikit-image==0.21.0',
    'Pillow==10.0.0',
    'requests==2.31.0',
    'tqdm==4.66.1',
    'python-dotenv==1.0.0',
    'pyyaml==6.0.1',
]

def install_packages():
    """Install essential packages"""
    print("\n" + "="*70)
    print("Installing Essential Packages for Crop Stress Detection")
    print("="*70 + "\n")
    
    for i, package in enumerate(ESSENTIAL_PACKAGES, 1):
        print(f"[{i}/{len(ESSENTIAL_PACKAGES)}] Installing {package}...")
        try:
            subprocess.check_call(
                [sys.executable, '-m', 'pip', 'install', package, '--quiet'],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"  ✓ {package} installed")
        except subprocess.CalledProcessError as e:
            print(f"  ✗ Error installing {package}: {e}")
            return False
    
    print("\n" + "="*70)
    print("✓ All essential packages installed successfully!")
    print("="*70)
    print("\nNext steps:")
    print("  1. Run: python examples/example1_basic_indices.py")
    print("  2. Check output/ folder for generated PNG files")
    print("\n")
    
    return True

if __name__ == "__main__":
    if install_packages():
        sys.exit(0)
    else:
        sys.exit(1)
