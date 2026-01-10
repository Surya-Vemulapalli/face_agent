"""Test script for multi-location weather agent functionality."""

import os
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
from src.weather_agent import WeatherAgent
from src.geocoding import GeocodingService
from src.weather_client import OpenWeatherClient

def test_geocoding_rate_limit():
    """Test that geocoding respects 1.5s rate limit."""
    print("="*80)
    print("TEST 1: Geocoding Rate Limiting (1.5s delays)")
    print("="*80)

    service = GeocodingService()
    locations = ["Tokyo", "Paris", "New York"]

    import time
    start_time = time.time()

    results = service.geocode_batch(locations)

    elapsed_time = time.time() - start_time
    expected_min_time = (len(locations) - 1) * 1.5  # Should have delays between calls

    print(f"\nGeocoded {len(locations)} locations")
    print(f"Elapsed time: {elapsed_time:.2f}s")
    print(f"Expected minimum time: {expected_min_time:.2f}s")
    print(f"✓ Rate limiting working: {elapsed_time >= expected_min_time}")

    for location, result in zip(locations, results):
        if result:
            lat, lon, name = result
            print(f"  {location} → {name} ({lat:.4f}, {lon:.4f})")
        else:
            print(f"  {location} → Failed to geocode")

    print()


def test_weather_rate_limit():
    """Test that weather API respects 1.25s rate limit."""
    print("="*80)
    print("TEST 2: Weather API Rate Limiting (1.25s delays)")
    print("="*80)

    client = OpenWeatherClient()

    # Test coordinates
    coords = [
        (35.6762, 139.6503),  # Tokyo
        (48.8566, 2.3522),     # Paris
        (40.7128, -74.0060)    # New York
    ]

    import time
    start_time = time.time()

    results = []
    for lat, lon in coords:
        try:
            weather = client.get_current_weather(lat, lon)
            results.append(weather)
        except Exception as e:
            print(f"Error fetching weather for ({lat}, {lon}): {e}")
            results.append(None)

    elapsed_time = time.time() - start_time
    expected_min_time = (len(coords) - 1) * 1.25

    print(f"\nFetched weather for {len(coords)} locations")
    print(f"Elapsed time: {elapsed_time:.2f}s")
    print(f"Expected minimum time: {expected_min_time:.2f}s")
    print(f"✓ Rate limiting working: {elapsed_time >= expected_min_time}")

    for (lat, lon), result in zip(coords, results):
        if result:
            temp = result.get('temp', 'N/A')
            condition = result.get('weather', [{}])[0].get('description', 'N/A')
            print(f"  ({lat}, {lon}) → {temp}°C, {condition}")
        else:
            print(f"  ({lat}, {lon}) → Failed to fetch")

    print()


def test_itinerary_analysis():
    """Test full itinerary analysis with multiple locations."""
    print("="*80)
    print("TEST 3: Full Itinerary Analysis (Single LLM Call)")
    print("="*80)

    load_dotenv()

    # Check for API keys
    if not os.getenv("OPENWEATHER_API_KEY"):
        print("❌ OPENWEATHER_API_KEY not found. Skipping test.")
        return

    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ GOOGLE_API_KEY not found. Skipping test.")
        return

    agent = WeatherAgent(llm_provider="google", units="metric")

    # Test itinerary
    itinerary = [
        ("2026-01-10", "Tokyo, Japan"),
        ("2026-01-15", "Paris, France"),
        ("2026-01-20", "New York, USA")
    ]

    print(f"\nAnalyzing itinerary with {len(itinerary)} locations:")
    for date, location in itinerary:
        print(f"  - {date}: {location}")

    print("\nProcessing (this will take ~10-15 seconds with rate limits)...")

    import time
    start_time = time.time()

    try:
        analysis = agent.analyze_weather_itinerary(itinerary)

        elapsed_time = time.time() - start_time

        print(f"\n✓ Analysis completed in {elapsed_time:.2f}s")
        print("\nAnalysis Preview (first 500 chars):")
        print("-" * 80)
        print(analysis[:500] + "...")
        print("-" * 80)

        # Verify it's a single LLM call by checking the output format
        if "## 📍 Weather by Destination" in analysis:
            print("\n✓ Output format correct (single LLM call)")
        else:
            print("\n⚠️  Output format unexpected")

    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()

    print()


def test_single_location_backward_compat():
    """Test that single location mode still works."""
    print("="*80)
    print("TEST 4: Backward Compatibility (Single Location)")
    print("="*80)

    load_dotenv()

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        print("❌ API keys not found. Skipping test.")
        return

    agent = WeatherAgent(llm_provider="google", units="metric")

    print("\nAnalyzing single location: Tokyo, Japan")

    try:
        analysis = agent.analyze_weather_by_location("Tokyo, Japan")

        print("\n✓ Single location analysis successful")
        print("\nAnalysis Preview (first 300 chars):")
        print("-" * 80)
        print(analysis[:300] + "...")
        print("-" * 80)

    except Exception as e:
        print(f"\n❌ Error: {e}")

    print()


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("MULTI-LOCATION WEATHER AGENT TEST SUITE")
    print("="*80 + "\n")

    load_dotenv()

    # Test 1: Geocoding rate limiting
    try:
        test_geocoding_rate_limit()
    except Exception as e:
        print(f"❌ Test 1 failed: {e}\n")

    # Test 2: Weather API rate limiting
    try:
        test_weather_rate_limit()
    except Exception as e:
        print(f"❌ Test 2 failed: {e}\n")

    # Test 3: Full itinerary analysis
    try:
        test_itinerary_analysis()
    except Exception as e:
        print(f"❌ Test 3 failed: {e}\n")

    # Test 4: Backward compatibility
    try:
        test_single_location_backward_compat()
    except Exception as e:
        print(f"❌ Test 4 failed: {e}\n")

    print("="*80)
    print("TEST SUITE COMPLETE")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
