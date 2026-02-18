#!/usr/bin/env python3
"""
Simple launcher menu for Crop Stress Detection System
"""

import subprocess
import sys
import os
from pathlib import Path

def get_python_executable():
    """Get the correct Python executable (from venv if available)"""
    venv_python = Path('venv/Scripts/python.exe')
    if venv_python.exists():
        return str(venv_python.absolute())
    return sys.executable

def main():
    print("\n" + "="*70)
    print(" "*15 + "CROP STRESS DETECTION SYSTEM")
    print(" "*12 + "Agricultural Satellite Analysis Platform")
    print("="*70 + "\n")
    
    print("Choose an option:\n")
    print("1. 🚀 Start Interactive Analysis (Recommended for most users)")
    print("2. 📖 View User Guide")
    print("3. 📊 View Example Analyses")
    print("4. ❓ View System Information")
    print("5. ❌ Exit\n")
    
    while True:
        choice = input("Select option (1-5): ").strip()
        
        if choice == '1':
            print("\nLaunching interactive application...\n")
            try:
                python_exe = get_python_executable()
                subprocess.run([python_exe, 'interactive_app.py'], check=True)
            except FileNotFoundError:
                print("❌ Could not find interactive_app.py")
            break
        
        elif choice == '2':
            try:
                print("\nOpening User Guide...\n")
                if Path('USER_GUIDE.md').exists():
                    with open('USER_GUIDE.md', 'r') as f:
                        print(f.read())
                else:
                    print("❌ USER_GUIDE.md not found")
            except Exception as e:
                print(f"❌ Error reading guide: {e}")
            break
        
        elif choice == '3':
            print("\n" + "="*70)
            print("AVAILABLE EXAMPLES")
            print("="*70)
            
            examples = [
                ("example1_basic_indices.py", "Calculate NDVI, NDRE, GNDVI indices"),
                ("example2_stress_classification.py", "Classify crop stress levels"),
                ("example3_download_sentinel.py", "Download real Sentinel-2 data"),
                ("example4_complete_pipeline.py", "Full analysis pipeline"),
                ("example5_ragi_analysis.py", "Ragi-specific stress detection"),
            ]
            
            for i, (file, desc) in enumerate(examples, 1):
                print(f"{i}. {file}")
                print(f"   └─ {desc}")
            
            run_example = input("\nRun example (enter number or 0 to skip): ").strip()
            if run_example.isdigit() and 0 < int(run_example) <= len(examples):
                example_file = examples[int(run_example)-1][0]
                print(f"\nRunning {example_file}...\n")
                try:
                    python_exe = get_python_executable()
                    subprocess.run([python_exe, f'examples/{example_file}'], check=True)
                except Exception as e:
                    print(f"❌ Error running example: {e}")
            break
        
        elif choice == '4':
            print("\n" + "="*70)
            print("SYSTEM INFORMATION")
            print("="*70)
            print("\n📋 Project: Crop Stress Detection System")
            print("🌾 Technology: Satellite-based Crop Analysis")
            print("🛰️  Data Source: Sentinel-2 (10m resolution, 5-day revisit)")
            print("📊 Algorithms: Spectral indexing, ML classification")
            print("🌍 Coverage: Global (with optimization for specific crops/regions)")
            print("\n🎯 Supported Crops:")
            print("   • Ragi (Finger Millet) - Tumkur, Karnataka")
            print("\n📈 Analysis Outputs:")
            print("   • NDVI - Vegetation vigor")
            print("   • NDRE - Nutrient/chlorophyll status")
            print("   • GNDVI - Green leaf area")
            print("   • Stress Classification - Healthy/Stressed/Severe")
            print("   • Detailed Reports - PDF/TXT format")
            print("\n📚 Documentation:")
            if Path('README.md').exists():
                print("   ✓ README.md")
            if Path('QUICK_START.md').exists():
                print("   ✓ QUICK_START.md")
            if Path('USER_GUIDE.md').exists():
                print("   ✓ USER_GUIDE.md")
            if Path('RAGI_IMPLEMENTATION_GUIDE.md').exists():
                print("   ✓ RAGI_IMPLEMENTATION_GUIDE.md")
            print("\n" + "="*70 + "\n")
            break
        
        elif choice == '5':
            print("\n👋 Thank you for using Crop Stress Detection System!\n")
            break
        
        else:
            print("❌ Invalid option. Please select 1-5.\n")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Application closed.\n")
        sys.exit(0)
