"""Test script to verify setup and configuration."""
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))


import sys
from pathlib import Path
from dotenv import load_dotenv
import os

print("="*80)
print("Weather Agent - Setup Verification")
print("="*80)

# Test 1: Check Python version
print("\n[1] Checking Python version...")
if sys.version_info >= (3, 9):
    print(f"   ✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
else:
    print(f"   ✗ Python {sys.version_info.major}.{sys.version_info.minor} - Need 3.9+")
    sys.exit(1)

# Test 2: Check dependencies
print("\n[2] Checking dependencies...")
required_packages = [
    'pydantic',
    'yaml',
    'tenacity',
    'requests',
    'dotenv'
]

missing_packages = []
for package in required_packages:
    try:
        __import__(package)
        print(f"   ✓ {package}")
    except ImportError:
        print(f"   ✗ {package} - MISSING")
        missing_packages.append(package)

if missing_packages:
    print(f"\n   Missing packages. Run: pip install -r requirements.txt")
    sys.exit(1)

# Test 3: Check .env file
print("\n[3] Checking environment file...")
env_path = Path(".env")
if env_path.exists():
    print("   ✓ .env file exists")
    load_dotenv()

    # Check for required variables
    weather_key = os.getenv("OPENWEATHER_API_KEY")
    home_lat = os.getenv("HOME_LATITUDE")
    home_lon = os.getenv("HOME_LONGITUDE")

    if weather_key:
        print(f"   ✓ OPENWEATHER_API_KEY set ({len(weather_key)} chars)")
    else:
        print("   ✗ OPENWEATHER_API_KEY not set")

    if home_lat and home_lon:
        print(f"   ✓ Home location set ({home_lat}, {home_lon})")
    else:
        print("   ⚠ HOME_LATITUDE or HOME_LONGITUDE not set (will use defaults)")
else:
    print("   ✗ .env file not found")
    print("   Copy .env.example to .env and add your API key")

# Test 4: Check config file
print("\n[4] Checking configuration file...")
config_path = Path("config.yaml")
if config_path.exists():
    print("   ✓ config.yaml exists")
else:
    print("   ⚠ config.yaml not found (optional)")

# Test 5: Check project structure
print("\n[5] Checking project structure...")
required_files = [
    "main.py",
    "src/__init__.py",
    "src/weather_client.py"
]

all_exist = True
for file in required_files:
    if Path(file).exists():
        print(f"   ✓ {file}")
    else:
        print(f"   ✗ {file} - MISSING")
        all_exist = False

if not all_exist:
    print("\n   Some files are missing!")

# Final summary
print("\n" + "="*80)
print("SETUP VERIFICATION COMPLETE")
print("="*80)

if not missing_packages and env_path.exists() and all_exist:
    print("\n✓ All checks passed! You're ready to run the agent.")
    print("\nRun: python main.py --forecast current")
    print("Test: python test_weather_api.py")
else:
    print("\n✗ Some checks failed. Please fix the issues above.")
    print("\nRefer to README.md for setup instructions.")

print("\n" + "="*80 + "\n")
