"""Comprehensive system test for the Weather Agent."""
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))


import os
import sys
import time
from dotenv import load_dotenv

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    """Print a formatted header."""
    print(f"\n{BLUE}{'='*80}")
    print(f"{text}")
    print(f"{'='*80}{RESET}\n")

def print_test(text):
    """Print test description."""
    print(f"{YELLOW}TEST: {text}{RESET}")

def print_success(text):
    """Print success message."""
    print(f"{GREEN}✓ {text}{RESET}")

def print_error(text):
    """Print error message."""
    print(f"{RED}✗ {text}{RESET}")

def print_info(text):
    """Print info message."""
    print(f"  {text}")

def test_imports():
    """Test that all required modules can be imported."""
    print_test("Testing module imports...")

    try:
        from src.weather_client import OpenWeatherClient
        print_success("OpenWeatherClient imported")
    except Exception as e:
        print_error(f"Failed to import OpenWeatherClient: {e}")
        return False

    try:
        from src.geocoding import GeocodingService
        print_success("GeocodingService imported")
    except Exception as e:
        print_error(f"Failed to import GeocodingService: {e}")
        return False

    try:
        from src.weather_agent import WeatherAgent
        print_success("WeatherAgent imported")
    except Exception as e:
        print_error(f"Failed to import WeatherAgent: {e}")
        return False

    return True

def test_env_vars():
    """Test that required environment variables are set."""
    print_test("Testing environment variables...")

    load_dotenv()

    required_vars = {
        "OPENWEATHER_API_KEY": "OpenWeather API",
        "GOOGLE_API_KEY": "Google Gemini API (recommended)",
    }

    optional_vars = {
        "ANTHROPIC_API_KEY": "Anthropic Claude API (optional)",
        "OPENAI_API_KEY": "OpenAI GPT API (optional)",
    }

    all_present = True

    for var, desc in required_vars.items():
        if os.getenv(var):
            print_success(f"{desc} key found")
        else:
            print_error(f"{desc} key missing ({var})")
            all_present = False

    for var, desc in optional_vars.items():
        if os.getenv(var):
            print_info(f"{desc} key found")
        else:
            print_info(f"{desc} key not found (optional)")

    return all_present

def test_geocoding_single():
    """Test single location geocoding."""
    print_test("Testing single location geocoding...")

    try:
        from src.geocoding import GeocodingService

        service = GeocodingService()
        result = service.geocode("Tokyo, Japan")

        if result:
            lat, lon, name = result
            print_success(f"Geocoded: {name}")
            print_info(f"Coordinates: ({lat:.4f}, {lon:.4f})")
            return True
        else:
            print_error("Geocoding returned None")
            return False

    except Exception as e:
        print_error(f"Geocoding failed: {e}")
        return False

def test_geocoding_batch():
    """Test batch geocoding with rate limiting."""
    print_test("Testing batch geocoding with rate limiting...")

    try:
        from src.geocoding import GeocodingService

        service = GeocodingService()
        locations = ["Paris, France", "New York, USA"]

        start_time = time.time()
        results = service.geocode_batch(locations)
        elapsed_time = time.time() - start_time

        expected_min_time = 1.5  # At least 1.5s delay between 2 calls

        if elapsed_time >= expected_min_time:
            print_success(f"Rate limiting working (took {elapsed_time:.2f}s, expected >{expected_min_time:.1f}s)")
        else:
            print_error(f"Rate limiting may not be working (took {elapsed_time:.2f}s, expected >{expected_min_time:.1f}s)")
            return False

        success_count = sum(1 for r in results if r is not None)
        print_info(f"Successfully geocoded {success_count}/{len(locations)} locations")

        return success_count > 0

    except Exception as e:
        print_error(f"Batch geocoding failed: {e}")
        return False

def test_weather_api():
    """Test weather API calls."""
    print_test("Testing weather API...")

    try:
        from src.weather_client import OpenWeatherClient

        client = OpenWeatherClient()

        # Test with Tokyo coordinates
        weather_data = client.get_current_weather(35.6762, 139.6503, units="metric")

        if weather_data and 'temp' in weather_data:
            temp = weather_data['temp']
            condition = weather_data.get('weather', [{}])[0].get('description', 'N/A')
            print_success(f"Weather data retrieved")
            print_info(f"Tokyo: {temp}°C, {condition}")
            return True
        else:
            print_error("Weather data incomplete or missing")
            return False

    except Exception as e:
        print_error(f"Weather API failed: {e}")
        return False

def test_weather_rate_limiting():
    """Test weather API rate limiting."""
    print_test("Testing weather API rate limiting...")

    try:
        from src.weather_client import OpenWeatherClient

        client = OpenWeatherClient()
        coords = [
            (35.6762, 139.6503),  # Tokyo
            (48.8566, 2.3522),     # Paris
        ]

        start_time = time.time()
        for lat, lon in coords:
            client.get_current_weather(lat, lon)
        elapsed_time = time.time() - start_time

        expected_min_time = 1.25  # At least 1.25s delay between 2 calls

        if elapsed_time >= expected_min_time:
            print_success(f"Rate limiting working (took {elapsed_time:.2f}s, expected >{expected_min_time:.2f}s)")
            return True
        else:
            print_error(f"Rate limiting may not be working (took {elapsed_time:.2f}s, expected >{expected_min_time:.2f}s)")
            return False

    except Exception as e:
        print_error(f"Weather rate limiting test failed: {e}")
        return False

def test_single_location_analysis():
    """Test single location weather analysis."""
    print_test("Testing single location analysis (AI-powered)...")

    try:
        from src.weather_agent import WeatherAgent

        load_dotenv()

        agent = WeatherAgent(llm_provider="google", units="metric")

        print_info("Analyzing weather for London...")
        analysis = agent.analyze_weather_by_location("London, UK")

        if analysis and len(analysis) > 100:
            print_success("Single location analysis completed")
            print_info(f"Analysis length: {len(analysis)} characters")

            # Check for expected sections
            has_temp_summary = "Temperature Summary" in analysis or "📊" in analysis
            has_recommendations = "Recommendations" in analysis or "🛡️" in analysis

            if has_temp_summary and has_recommendations:
                print_info("Expected sections found in output")
                return True
            else:
                print_error("Some expected sections missing from output")
                return False
        else:
            print_error("Analysis output too short or empty")
            return False

    except Exception as e:
        print_error(f"Single location analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_multi_location_analysis():
    """Test multi-location itinerary analysis."""
    print_test("Testing multi-location itinerary analysis (AI-powered)...")

    try:
        from src.weather_agent import WeatherAgent

        load_dotenv()

        agent = WeatherAgent(llm_provider="google", units="metric")

        itinerary = [
            ("2026-01-10", "Tokyo"),
            ("2026-01-15", "Paris"),
        ]

        print_info("Analyzing 2-location itinerary...")
        start_time = time.time()
        analysis = agent.analyze_weather_itinerary(itinerary)
        elapsed_time = time.time() - start_time

        print_info(f"Analysis completed in {elapsed_time:.2f}s")

        if analysis and len(analysis) > 200:
            print_success("Multi-location analysis completed")
            print_info(f"Analysis length: {len(analysis)} characters")

            # Check for expected sections
            has_destinations = "Weather by Destination" in analysis or "📍" in analysis
            has_assessment = "Overall Trip" in analysis or "🌤️" in analysis
            has_packing = "Packing" in analysis or "🎒" in analysis

            if has_destinations and has_assessment and has_packing:
                print_info("All expected sections found in output")
                return True
            else:
                print_error("Some expected sections missing from output")
                print_info(f"Destinations: {has_destinations}, Assessment: {has_assessment}, Packing: {has_packing}")
                return False
        else:
            print_error("Analysis output too short or empty")
            return False

    except Exception as e:
        print_error(f"Multi-location analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_error_handling():
    """Test error handling for invalid inputs."""
    print_test("Testing error handling...")

    try:
        from src.geocoding import GeocodingService
        from src.weather_agent import WeatherAgent

        # Test invalid location geocoding
        service = GeocodingService()
        result = service.geocode("InvalidCity123XYZ999")

        if result is None:
            print_success("Invalid location handled gracefully (returns None)")
        else:
            print_error("Invalid location did not return None")
            return False

        # Test itinerary with one invalid location
        load_dotenv()
        agent = WeatherAgent(llm_provider="google", units="metric")

        itinerary = [
            ("2026-01-10", "Tokyo"),
            ("2026-01-15", "InvalidCity123XYZ999"),
        ]

        print_info("Testing itinerary with invalid location...")
        analysis = agent.analyze_weather_itinerary(itinerary)

        # Check if the invalid location is mentioned and explained in the output
        # The LLM may rephrase "Could not geocode" in various ways
        error_indicators = [
            "Could not geocode" in analysis,
            "could not be geocoded" in analysis,
            "InvalidCity123XYZ999" in analysis,
            "no weather data is available" in analysis,
            "N/A" in analysis and "InvalidCity" in analysis,
        ]

        if any(error_indicators):
            print_success("Invalid location in itinerary handled gracefully")
            print_info("Error properly reported in analysis output")
            return True
        else:
            print_error("Invalid location error not properly reported")
            return False

    except Exception as e:
        print_error(f"Error handling test failed: {e}")
        return False

def main():
    """Run all system tests."""
    print_header("🧪 WEATHER AGENT - COMPREHENSIVE SYSTEM TEST")

    results = {}

    # Run all tests
    print_header("1. MODULE IMPORTS")
    results['imports'] = test_imports()

    print_header("2. ENVIRONMENT VARIABLES")
    results['env_vars'] = test_env_vars()

    if not results['env_vars']:
        print(f"\n{RED}⚠️  Cannot continue without required API keys{RESET}")
        print(f"{YELLOW}Please set up your .env file with required API keys{RESET}")
        sys.exit(1)

    print_header("3. SINGLE LOCATION GEOCODING")
    results['geocoding_single'] = test_geocoding_single()

    print_header("4. BATCH GEOCODING + RATE LIMITING")
    results['geocoding_batch'] = test_geocoding_batch()

    print_header("5. WEATHER API")
    results['weather_api'] = test_weather_api()

    print_header("6. WEATHER API RATE LIMITING")
    results['weather_rate_limit'] = test_weather_rate_limiting()

    print_header("7. SINGLE LOCATION ANALYSIS (AI)")
    results['single_analysis'] = test_single_location_analysis()

    print_header("8. MULTI-LOCATION ANALYSIS (AI)")
    results['multi_analysis'] = test_multi_location_analysis()

    print_header("9. ERROR HANDLING")
    results['error_handling'] = test_error_handling()

    # Summary
    print_header("📊 TEST SUMMARY")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    print(f"\nTotal Tests: {total}")
    print(f"{GREEN}Passed: {passed}{RESET}")
    print(f"{RED}Failed: {total - passed}{RESET}")

    print("\nDetailed Results:")
    for test_name, result in results.items():
        status = f"{GREEN}✓ PASS{RESET}" if result else f"{RED}✗ FAIL{RESET}"
        print(f"  {test_name.replace('_', ' ').title()}: {status}")

    # Overall result
    print(f"\n{'='*80}")
    if passed == total:
        print(f"{GREEN}🎉 ALL TESTS PASSED! System is fully functional.{RESET}")
        print(f"{'='*80}\n")
        sys.exit(0)
    else:
        print(f"{RED}❌ SOME TESTS FAILED. Please review errors above.{RESET}")
        print(f"{'='*80}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
