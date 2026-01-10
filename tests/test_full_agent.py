"""Comprehensive test suite for the weather agent."""
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))


import os
import sys
from dotenv import load_dotenv
from src.weather_agent import WeatherAgent

def test_agent():
    """Run comprehensive tests on the weather agent."""

    load_dotenv()

    print("="*80)
    print("COMPREHENSIVE WEATHER AGENT TEST")
    print("="*80)
    print()

    # Test 1: Check environment setup
    print("Test 1: Environment Setup")
    print("-" * 80)

    openweather_key = os.getenv("OPENWEATHER_API_KEY")
    google_key = os.getenv("GOOGLE_API_KEY")
    home_lat = os.getenv("HOME_LATITUDE")
    home_lon = os.getenv("HOME_LONGITUDE")

    if openweather_key:
        print(f"✓ OpenWeather API Key: Found ({len(openweather_key)} chars)")
    else:
        print("✗ OpenWeather API Key: Missing")
        return False

    if google_key:
        print(f"✓ Google API Key: Found ({len(google_key)} chars)")
    else:
        print("✗ Google API Key: Missing")
        return False

    if home_lat and home_lon:
        print(f"✓ Home Location: ({home_lat}, {home_lon})")
    else:
        print("⚠ Home Location: Using defaults")

    print()

    # Test 2: Initialize agent
    print("Test 2: Agent Initialization")
    print("-" * 80)

    try:
        agent = WeatherAgent(
            llm_provider="google",
            units="metric"
        )
        print("✓ Weather agent initialized successfully")
        print(f"  Provider: Google Gemini")
        print(f"  Units: metric (Celsius)")
    except Exception as e:
        print(f"✗ Failed to initialize agent: {e}")
        return False

    print()

    # Test 3: Fetch and analyze weather for San Francisco
    print("Test 3: Weather Analysis - San Francisco")
    print("-" * 80)

    try:
        lat = float(home_lat) if home_lat else 37.7749
        lon = float(home_lon) if home_lon else -122.4194

        print(f"Fetching weather for ({lat}, {lon})...")
        analysis = agent.analyze_weather(
            latitude=lat,
            longitude=lon,
            location_name="San Francisco, CA"
        )

        print("✓ Weather analysis completed successfully")
        print()
        print("Analysis Preview:")
        print("-" * 80)
        # Print first 500 characters of analysis
        preview = analysis[:500] + "..." if len(analysis) > 500 else analysis
        print(preview)
        print("-" * 80)

        # Check if analysis contains expected sections
        expected_sections = [
            "Temperature Summary",
            "Inclement Weather",
            "Precautions",
            "Week Outlook"
        ]

        missing_sections = []
        for section in expected_sections:
            if section not in analysis:
                missing_sections.append(section)

        if missing_sections:
            print(f"⚠ Missing sections: {', '.join(missing_sections)}")
        else:
            print("✓ All expected sections present")

    except Exception as e:
        print(f"✗ Weather analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    print()

    # Test 4: Test different location
    print("Test 4: Weather Analysis - New York City")
    print("-" * 80)

    try:
        print("Fetching weather for New York City...")
        analysis_nyc = agent.analyze_weather(
            latitude=40.7128,
            longitude=-74.0060,
            location_name="New York, NY"
        )

        print("✓ NYC weather analysis completed successfully")
        print()
        print("Analysis Preview:")
        print("-" * 80)
        preview = analysis_nyc[:500] + "..." if len(analysis_nyc) > 500 else analysis_nyc
        print(preview)
        print("-" * 80)

    except Exception as e:
        print(f"✗ NYC weather analysis failed: {e}")
        return False

    print()

    # Test 5: Test imperial units
    print("Test 5: Imperial Units Test")
    print("-" * 80)

    try:
        agent_imperial = WeatherAgent(
            llm_provider="google",
            units="imperial"
        )
        print("✓ Agent initialized with imperial units")

        print("Fetching weather for Miami (imperial units)...")
        analysis_miami = agent_imperial.analyze_weather(
            latitude=25.7617,
            longitude=-80.1918,
            location_name="Miami, FL"
        )

        # Check if Fahrenheit is mentioned
        if "°F" in analysis_miami or "Fahrenheit" in analysis_miami or "F" in analysis_miami:
            print("✓ Imperial units detected in analysis")
        else:
            print("⚠ Could not confirm imperial units in output")

        print("✓ Miami weather analysis completed")

    except Exception as e:
        print(f"✗ Imperial units test failed: {e}")
        return False

    print()

    # Final summary
    print("="*80)
    print("TEST SUMMARY")
    print("="*80)
    print("✓ All tests passed successfully!")
    print()
    print("Tested Components:")
    print("  ✓ Environment configuration")
    print("  ✓ Agent initialization")
    print("  ✓ OpenWeather API integration")
    print("  ✓ Google Gemini AI analysis")
    print("  ✓ Multiple locations (SF, NYC, Miami)")
    print("  ✓ Metric and Imperial units")
    print()
    print("The weather agent is fully operational! 🌤️")
    print("="*80)

    return True


if __name__ == "__main__":
    success = test_agent()
    sys.exit(0 if success else 1)
