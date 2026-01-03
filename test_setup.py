"""Test script to verify setup and configuration."""

import sys
from pathlib import Path
from dotenv import load_dotenv
import os

print("="*80)
print("Facebook Marketplace Agent - Setup Verification")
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
    'langgraph',
    'langchain',
    'langchain_openai',
    'langchain_anthropic',
    'pydantic',
    'yaml',
    'geopy',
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
    fb_token = os.getenv("FACEBOOK_ACCESS_TOKEN")
    openai_key = os.getenv("OPENAI_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    home_lat = os.getenv("HOME_LATITUDE")
    home_lon = os.getenv("HOME_LONGITUDE")

    if fb_token:
        print(f"   ✓ FACEBOOK_ACCESS_TOKEN set ({len(fb_token)} chars)")
    else:
        print("   ✗ FACEBOOK_ACCESS_TOKEN not set")

    if openai_key or anthropic_key:
        if openai_key:
            print(f"   ✓ OPENAI_API_KEY set ({len(openai_key)} chars)")
        if anthropic_key:
            print(f"   ✓ ANTHROPIC_API_KEY set ({len(anthropic_key)} chars)")
    else:
        print("   ✗ No LLM API key set (need OPENAI_API_KEY or ANTHROPIC_API_KEY)")

    if home_lat and home_lon:
        print(f"   ✓ Home location set ({home_lat}, {home_lon})")
    else:
        print("   ✗ HOME_LATITUDE or HOME_LONGITUDE not set")
else:
    print("   ✗ .env file not found")
    print("   Copy .env.example to .env and add your API keys")

# Test 4: Check config file
print("\n[4] Checking configuration file...")
config_path = Path("config.yaml")
if config_path.exists():
    print("   ✓ config.yaml exists")

    try:
        from src.config import AgentConfig
        config = AgentConfig.from_yaml("config.yaml")
        print(f"   ✓ Configuration is valid")
        print(f"   ✓ LLM Provider: {config.llm_provider}")
        print(f"   ✓ Enabled categories: {len(config.get_enabled_categories())}")
    except Exception as e:
        print(f"   ✗ Configuration error: {e}")
else:
    print("   ✗ config.yaml not found")

# Test 5: Check project structure
print("\n[5] Checking project structure...")
required_files = [
    "main.py",
    "src/__init__.py",
    "src/config.py",
    "src/models.py",
    "src/facebook_client.py",
    "src/agent_graph.py",
    "src/utils.py"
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

if not missing_packages and env_path.exists() and config_path.exists() and all_exist:
    print("\n✓ All checks passed! You're ready to run the agent.")
    print("\nRun: python main.py")
else:
    print("\n✗ Some checks failed. Please fix the issues above.")
    print("\nRefer to QUICKSTART.md for setup instructions.")

print("\n" + "="*80 + "\n")
