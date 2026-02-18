"""
Setup and Quick Start Guide
Run this script to set up your development environment
"""

import os
import sys
from pathlib import Path
import subprocess


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def check_python_version():
    """Verify Python version"""
    print_header("1. Checking Python Version")
    
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✓ Python version is compatible\n")
        return True
    else:
        print("✗ Python 3.8 or higher required\n")
        return False


def create_virtual_env():
    """Create virtual environment"""
    print_header("2. Creating Virtual Environment")
    
    venv_path = "venv"
    
    if Path(venv_path).exists():
        print(f"✓ Virtual environment already exists at {venv_path}\n")
        return venv_path
    
    try:
        print(f"Creating virtual environment at {venv_path}...")
        subprocess.run([sys.executable, "-m", "venv", venv_path], check=True)
        print(f"✓ Virtual environment created\n")
        return venv_path
    except Exception as e:
        print(f"✗ Failed to create virtual environment: {e}\n")
        return None


def activate_venv_instructions(venv_path):
    """Print activation instructions"""
    print_header("3. Activating Virtual Environment")
    
    if sys.platform == "win32":
        activate_cmd = f"{venv_path}\\Scripts\\activate"
        print(f"Run this command to activate the virtual environment:\n")
        print(f"  {activate_cmd}\n")
    else:
        activate_cmd = f"source {venv_path}/bin/activate"
        print(f"Run this command to activate the virtual environment:\n")
        print(f"  {activate_cmd}\n")
    
    return activate_cmd


def install_requirements():
    """Install Python packages"""
    print_header("4. Installing Dependencies")
    
    if not Path("requirements.txt").exists():
        print("✗ requirements.txt not found\n")
        return False
    
    try:
        print("Installing packages from requirements.txt...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✓ Dependencies installed successfully\n")
        return True
    except Exception as e:
        print(f"✗ Failed to install dependencies: {e}\n")
        return False


def setup_environment_file():
    """Create .env file from template"""
    print_header("5. Setting Up Environment Configuration")
    
    env_file = ".env"
    env_example = ".env.example"
    
    if Path(env_file).exists():
        print(f"✓ {env_file} already exists\n")
        return True
    
    if Path(env_example).exists():
        try:
            with open(env_example, 'r') as f:
                example_content = f.read()
            
            with open(env_file, 'w') as f:
                f.write(example_content)
            
            print(f"✓ Created {env_file} from template")
            print(f"\nPlease edit {env_file} and add your credentials:")
            print("  - SENTINEL_USERNAME")
            print("  - SENTINEL_PASSWORD")
            print("  - Study area coordinates (LATITUDE, LONGITUDE)\n")
            return True
        except Exception as e:
            print(f"✗ Failed to create .env file: {e}\n")
            return False
    else:
        print(f"✗ {env_example} not found\n")
        return False


def create_directories():
    """Create required directories"""
    print_header("6. Creating Project Directories")
    
    directories = [
        "data/raw",
        "data/processed",
        "output",
        "notebooks"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created {directory}/")
    
    print()


def run_example():
    """Offer to run an example"""
    print_header("7. Running Example")
    
    print("Run one of the example scripts to test your setup:\n")
    print("  python examples/example1_basic_indices.py")
    print("  python examples/example2_stress_classification.py")
    print("  python examples/example4_complete_pipeline.py\n")


def main():
    """Main setup function"""
    print("\n")
    print("*" * 70)
    print("*" + " " * 68 + "*")
    print("*  CROP STRESS DETECTION - PROJECT SETUP" + " " * 27 + "*")
    print("*" + " " * 68 + "*")
    print("*" * 70)
    
    # Step 1: Check Python
    if not check_python_version():
        print("Please install Python 3.8 or higher")
        sys.exit(1)
    
    # Step 2: Create virtual environment
    venv_path = create_virtual_env()
    if not venv_path:
        print("Failed to create virtual environment")
        sys.exit(1)
    
    # Step 3: Activation instructions
    activate_cmd = activate_venv_instructions(venv_path)
    
    # Step 4: Install requirements
    print("Note: Make sure your virtual environment is activated first!\n")
    response = input("Have you activated the virtual environment? (y/n): ").lower()
    
    if response != 'y':
        print("\nPlease activate your virtual environment and run this script again.")
        sys.exit(1)
    
    if not install_requirements():
        print("Failed to install dependencies")
        sys.exit(1)
    
    # Step 5: Setup environment
    if not setup_environment_file():
        print("Failed to set up environment file")
        sys.exit(1)
    
    # Step 6: Create directories
    create_directories()
    
    # Step 7: Run example
    run_example()
    
    # Summary
    print_header("Setup Complete!")
    
    print("Next steps:")
    print("1. Edit .env file with your Sentinel-2 credentials")
    print("2. Run examples to test your installation")
    print("3. Check README.md for detailed documentation")
    print("4. Start your project development!\n")
    
    print("For more information, see README.md")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()
