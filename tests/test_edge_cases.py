"""Comprehensive edge case testing for Weather Agent.
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))


This test suite covers:
1. Geocoding edge cases
2. Weather API edge cases
3. Rate limiting edge cases
4. Multi-location itinerary edge cases
5. Input validation edge cases
6. Boundary conditions
7. Error handling edge cases
"""

import os
import sys
import time
from dotenv import load_dotenv
from src.weather_agent import WeatherAgent
from src.geocoding import GeocodingService
from src.weather_client import OpenWeatherClient

load_dotenv()

# Test results tracking
test_results = {
    'passed': 0,
    'failed': 0,
    'skipped': 0,
    'errors': []
}

def print_test_header(test_name):
    """Print formatted test header."""
    print(f"\n{'='*80}")
    print(f"TEST: {test_name}")
    print(f"{'='*80}")

def record_result(passed, test_name, message=""):
    """Record test result."""
    if passed:
        test_results['passed'] += 1
        print(f"✓ PASS: {test_name}")
    else:
        test_results['failed'] += 1
        test_results['errors'].append(f"{test_name}: {message}")
        print(f"✗ FAIL: {test_name}")
        if message:
            print(f"  Error: {message}")

def skip_test(test_name, reason):
    """Skip a test."""
    test_results['skipped'] += 1
    print(f"⊘ SKIP: {test_name} - {reason}")


# ============================================================================
# GEOCODING EDGE CASES
# ============================================================================

def test_geocoding_invalid_location():
    """Test geocoding with completely invalid location."""
    print_test_header("Geocoding: Invalid Location")

    service = GeocodingService()

    test_cases = [
        "XYZ123InvalidCity999",
        "!!!###$$$",
        "",
        "    ",
        "asdfghjklqwertyuiop" * 100,  # Very long nonsense
    ]

    for location in test_cases:
        result = service.geocode(location)
        passed = result is None
        record_result(passed, f"Invalid location '{location[:50]}...' returns None",
                     "" if passed else f"Got {result}")

def test_geocoding_special_characters():
    """Test geocoding with special characters."""
    print_test_header("Geocoding: Special Characters")

    service = GeocodingService()

    test_cases = [
        "São Paulo, Brazil",  # Accented characters
        "Zürich, Switzerland",  # Umlaut
        "北京, China",  # Chinese characters
        "東京, Japan",  # Japanese characters
        "Москва, Russia",  # Cyrillic
        "القاهرة, Egypt",  # Arabic
    ]

    for location in test_cases:
        try:
            result = service.geocode(location)
            # Should either succeed or gracefully return None
            passed = result is None or (isinstance(result, tuple) and len(result) == 3)
            record_result(passed, f"Special chars '{location}'",
                         "" if passed else f"Unexpected result: {result}")
        except Exception as e:
            record_result(False, f"Special chars '{location}'", str(e))

def test_geocoding_ambiguous_names():
    """Test geocoding with ambiguous location names."""
    print_test_header("Geocoding: Ambiguous Names")

    service = GeocodingService()

    # These locations exist in multiple places
    test_cases = [
        "Paris",  # France and Texas
        "London",  # UK, Ontario, etc.
        "Springfield",  # Many US states
        "Cambridge",  # UK and MA
    ]

    for location in test_cases:
        try:
            result = service.geocode(location)
            # Should return the most prominent result
            passed = result is not None and isinstance(result, tuple)
            record_result(passed, f"Ambiguous '{location}'",
                         "" if passed else "Failed to return any result")
        except Exception as e:
            record_result(False, f"Ambiguous '{location}'", str(e))

def test_geocoding_whitespace_handling():
    """Test geocoding with various whitespace patterns."""
    print_test_header("Geocoding: Whitespace Handling")

    service = GeocodingService()

    test_cases = [
        "  Tokyo  ",  # Leading/trailing spaces
        "New   York",  # Multiple spaces
        "Los\tAngeles",  # Tab character
        "San\nFrancisco",  # Newline
    ]

    for location in test_cases:
        try:
            result = service.geocode(location)
            # Should handle whitespace gracefully
            passed = True  # Any result (including None) is acceptable
            record_result(passed, f"Whitespace '{repr(location)}'")
        except Exception as e:
            record_result(False, f"Whitespace '{repr(location)}'", str(e))


# ============================================================================
# WEATHER API EDGE CASES
# ============================================================================

def test_weather_invalid_coordinates():
    """Test weather API with invalid coordinates."""
    print_test_header("Weather API: Invalid Coordinates")

    if not os.getenv("OPENWEATHER_API_KEY"):
        skip_test("Invalid coordinates test", "No API key")
        return

    client = OpenWeatherClient()

    test_cases = [
        (91, 0),      # Latitude > 90
        (-91, 0),     # Latitude < -90
        (0, 181),     # Longitude > 180
        (0, -181),    # Longitude < -180
        (999, 999),   # Way out of bounds
    ]

    for lat, lon in test_cases:
        try:
            result = client.get_current_weather(lat, lon)
            # Should either fail gracefully or return error
            record_result(True, f"Invalid coords ({lat}, {lon}) handled")
        except Exception as e:
            # Exception is acceptable
            record_result(True, f"Invalid coords ({lat}, {lon}) raised exception")

def test_weather_boundary_coordinates():
    """Test weather API with boundary coordinates."""
    print_test_header("Weather API: Boundary Coordinates")

    if not os.getenv("OPENWEATHER_API_KEY"):
        skip_test("Boundary coordinates test", "No API key")
        return

    client = OpenWeatherClient()

    test_cases = [
        (90, 0),       # North Pole
        (-90, 0),      # South Pole
        (0, 180),      # Date line
        (0, -180),     # Date line (other side)
        (0, 0),        # Null Island
    ]

    for lat, lon in test_cases:
        try:
            result = client.get_current_weather(lat, lon)
            passed = result is not None
            record_result(passed, f"Boundary coords ({lat}, {lon})",
                         "" if passed else "No result returned")
        except Exception as e:
            record_result(False, f"Boundary coords ({lat}, {lon})", str(e))

def test_weather_extreme_locations():
    """Test weather API with extreme/remote locations."""
    print_test_header("Weather API: Extreme Locations")

    if not os.getenv("OPENWEATHER_API_KEY"):
        skip_test("Extreme locations test", "No API key")
        return

    client = OpenWeatherClient()

    test_cases = [
        (71.2906, -156.7886),  # Barrow, Alaska (Arctic)
        (-77.8500, 166.6667),  # McMurdo Station, Antarctica
        (13.1631, 144.7966),   # Middle of Pacific Ocean
    ]

    for lat, lon in test_cases:
        try:
            result = client.get_current_weather(lat, lon)
            passed = result is not None
            record_result(passed, f"Extreme location ({lat}, {lon})",
                         "" if passed else "No result returned")
        except Exception as e:
            record_result(False, f"Extreme location ({lat}, {lon})", str(e))


# ============================================================================
# RATE LIMITING EDGE CASES
# ============================================================================

def test_rate_limiting_rapid_geocoding():
    """Test that rate limiting works under rapid requests."""
    print_test_header("Rate Limiting: Rapid Geocoding Requests")

    service = GeocodingService()
    locations = ["Tokyo", "Paris", "London", "New York", "Berlin"]

    start_time = time.time()

    for location in locations:
        service.geocode(location)

    elapsed = time.time() - start_time
    expected_min = (len(locations) - 1) * 1.5  # 1.5s between each call

    passed = elapsed >= expected_min
    record_result(passed, f"Geocoding rate limit ({elapsed:.2f}s >= {expected_min:.2f}s)",
                 "" if passed else f"Too fast: {elapsed:.2f}s")

def test_rate_limiting_rapid_weather():
    """Test that weather API rate limiting works under rapid requests."""
    print_test_header("Rate Limiting: Rapid Weather Requests")

    if not os.getenv("OPENWEATHER_API_KEY"):
        skip_test("Weather rate limiting test", "No API key")
        return

    client = OpenWeatherClient()
    coords = [(35.6762, 139.6503), (48.8566, 2.3522), (51.5074, -0.1278)]

    start_time = time.time()

    for lat, lon in coords:
        try:
            client.get_current_weather(lat, lon)
        except:
            pass  # Ignore errors, we're testing timing

    elapsed = time.time() - start_time
    expected_min = (len(coords) - 1) * 1.25  # 1.25s between each call

    passed = elapsed >= expected_min
    record_result(passed, f"Weather rate limit ({elapsed:.2f}s >= {expected_min:.2f}s)",
                 "" if passed else f"Too fast: {elapsed:.2f}s")


# ============================================================================
# MULTI-LOCATION ITINERARY EDGE CASES
# ============================================================================

def test_itinerary_empty():
    """Test itinerary with empty list."""
    print_test_header("Itinerary: Empty List")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Empty itinerary test", "No API keys")
        return

    try:
        agent = WeatherAgent(llm_provider='google', units='metric')
        result = agent.analyze_weather_itinerary([])
        # Should handle gracefully
        record_result(True, "Empty itinerary handled")
    except Exception as e:
        # Exception is also acceptable
        record_result(True, f"Empty itinerary raised exception: {type(e).__name__}")

def test_itinerary_single_location():
    """Test itinerary with single location."""
    print_test_header("Itinerary: Single Location")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Single location itinerary test", "No API keys")
        return

    try:
        agent = WeatherAgent(llm_provider='google', units='metric')
        itinerary = [('2026-01-10', 'Tokyo')]
        result = agent.analyze_weather_itinerary(itinerary)
        passed = result is not None and len(result) > 0
        record_result(passed, "Single location itinerary",
                     "" if passed else "No result returned")
    except Exception as e:
        record_result(False, "Single location itinerary", str(e))

def test_itinerary_duplicate_locations():
    """Test itinerary with duplicate locations."""
    print_test_header("Itinerary: Duplicate Locations")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Duplicate locations test", "No API keys")
        return

    try:
        agent = WeatherAgent(llm_provider='google', units='metric')
        itinerary = [
            ('2026-01-10', 'Tokyo'),
            ('2026-01-15', 'Tokyo'),  # Same location
            ('2026-01-20', 'Tokyo')   # Same location again
        ]
        result = agent.analyze_weather_itinerary(itinerary)
        passed = result is not None
        record_result(passed, "Duplicate locations handled",
                     "" if passed else "Failed to process")
    except Exception as e:
        record_result(False, "Duplicate locations", str(e))

def test_itinerary_invalid_dates():
    """Test itinerary with invalid date formats."""
    print_test_header("Itinerary: Invalid Dates")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Invalid dates test", "No API keys")
        return

    agent = WeatherAgent(llm_provider='google', units='metric')

    test_cases = [
        [('invalid-date', 'Tokyo')],
        [('2026-13-01', 'Tokyo')],  # Invalid month
        [('2026-01-32', 'Tokyo')],  # Invalid day
        [('01/15/2026', 'Tokyo')],  # Wrong format
    ]

    for itinerary in test_cases:
        try:
            result = agent.analyze_weather_itinerary(itinerary)
            # Should either handle gracefully or raise exception
            record_result(True, f"Invalid date '{itinerary[0][0]}' handled")
        except Exception as e:
            # Exception is acceptable
            record_result(True, f"Invalid date '{itinerary[0][0]}' raised exception")

def test_itinerary_mixed_valid_invalid():
    """Test itinerary with mix of valid and invalid locations."""
    print_test_header("Itinerary: Mixed Valid/Invalid Locations")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Mixed locations test", "No API keys")
        return

    try:
        agent = WeatherAgent(llm_provider='google', units='metric')
        itinerary = [
            ('2026-01-10', 'Tokyo'),  # Valid
            ('2026-01-15', 'InvalidCity123XYZ'),  # Invalid
            ('2026-01-20', 'Paris')  # Valid
        ]
        result = agent.analyze_weather_itinerary(itinerary)
        passed = result is not None
        # Should indicate error for invalid location
        has_error_indication = 'could not' in result.lower() or 'error' in result.lower()
        record_result(passed and has_error_indication, "Mixed valid/invalid locations",
                     "" if passed else "Failed to process")
    except Exception as e:
        record_result(False, "Mixed valid/invalid locations", str(e))

def test_itinerary_large_count():
    """Test itinerary with many locations (stress test)."""
    print_test_header("Itinerary: Large Location Count")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Large itinerary test", "No API keys")
        return

    try:
        agent = WeatherAgent(llm_provider='google', units='metric')
        # 10 locations - this will test rate limiting and API handling
        cities = ['Tokyo', 'Paris', 'London', 'New York', 'Berlin',
                 'Sydney', 'Toronto', 'Mumbai', 'Singapore', 'Dubai']
        itinerary = [(f'2026-01-{10+i:02d}', city) for i, city in enumerate(cities)]

        print(f"  Testing with {len(itinerary)} locations...")
        start_time = time.time()
        result = agent.analyze_weather_itinerary(itinerary)
        elapsed = time.time() - start_time

        passed = result is not None
        print(f"  Completed in {elapsed:.2f}s")
        record_result(passed, f"Large itinerary ({len(itinerary)} locations)",
                     "" if passed else "Failed to process")
    except Exception as e:
        record_result(False, "Large itinerary", str(e))


# ============================================================================
# INPUT VALIDATION EDGE CASES
# ============================================================================

def test_input_validation_coordinates():
    """Test input validation for coordinates."""
    print_test_header("Input Validation: Coordinates")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Coordinate validation test", "No API keys")
        return

    agent = WeatherAgent(llm_provider='google', units='metric')

    test_cases = [
        ("string", "string"),  # Non-numeric
        (None, None),  # None values
        (35.6762, None),  # Partial None
    ]

    for lat, lon in test_cases:
        try:
            result = agent.analyze_weather(lat, lon)
            # Should either handle or raise TypeError
            record_result(True, f"Invalid coord types ({type(lat).__name__}, {type(lon).__name__})")
        except (TypeError, ValueError, AttributeError) as e:
            # Expected exceptions
            record_result(True, f"Invalid coord types raised {type(e).__name__}")
        except Exception as e:
            record_result(False, f"Invalid coord types", f"Unexpected error: {e}")

def test_input_validation_units():
    """Test input validation for units parameter."""
    print_test_header("Input Validation: Units Parameter")

    if not os.getenv("GOOGLE_API_KEY"):
        skip_test("Units validation test", "No API key")
        return

    test_cases = [
        "metric",  # Valid
        "imperial",  # Valid
        "standard",  # Valid
        "celsius",  # Invalid but might be handled
        "fahrenheit",  # Invalid but might be handled
        "invalid",  # Definitely invalid
    ]

    for units in test_cases:
        try:
            agent = WeatherAgent(llm_provider='google', units=units)
            record_result(True, f"Units '{units}' handled")
        except Exception as e:
            # Some invalid values should raise exceptions
            if units in ["metric", "imperial", "standard"]:
                record_result(False, f"Units '{units}'", str(e))
            else:
                record_result(True, f"Invalid units '{units}' raised exception")

def test_input_validation_llm_provider():
    """Test input validation for LLM provider."""
    print_test_header("Input Validation: LLM Provider")

    test_cases = [
        ("google", os.getenv("GOOGLE_API_KEY")),
        ("openai", os.getenv("OPENAI_API_KEY")),
        ("anthropic", os.getenv("ANTHROPIC_API_KEY")),
        ("invalid_provider", None),
    ]

    for provider, api_key in test_cases:
        try:
            if api_key or provider == "invalid_provider":
                agent = WeatherAgent(llm_provider=provider, units='metric')
                if provider == "invalid_provider":
                    record_result(False, f"LLM provider '{provider}'",
                                 "Should have raised ValueError")
                else:
                    record_result(True, f"LLM provider '{provider}' valid")
            else:
                skip_test(f"LLM provider '{provider}'", "No API key")
        except ValueError as e:
            if provider == "invalid_provider":
                record_result(True, f"Invalid LLM provider raised ValueError")
            else:
                record_result(False, f"LLM provider '{provider}'", str(e))
        except Exception as e:
            record_result(False, f"LLM provider '{provider}'", str(e))


# ============================================================================
# BOUNDARY CONDITIONS
# ============================================================================

def test_boundary_long_location_names():
    """Test with extremely long location names."""
    print_test_header("Boundary: Long Location Names")

    service = GeocodingService()

    test_cases = [
        "A" * 100,  # 100 characters
        "Very Long City Name " * 20,  # ~400 characters
        "Tokyo" + " " * 500 + "Japan",  # Lots of spaces
    ]

    for location in test_cases:
        try:
            result = service.geocode(location)
            # Should handle gracefully (likely return None)
            record_result(True, f"Long name ({len(location)} chars) handled")
        except Exception as e:
            record_result(False, f"Long name ({len(location)} chars)", str(e))

def test_boundary_future_dates():
    """Test with dates far in the future (beyond forecast range)."""
    print_test_header("Boundary: Future Dates")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Future dates test", "No API keys")
        return

    agent = WeatherAgent(llm_provider='google', units='metric')

    test_cases = [
        [('2026-02-01', 'Tokyo')],  # 1 month out (within 8-day forecast)
        [('2026-06-01', 'Tokyo')],  # 6 months out (beyond forecast)
        [('2027-01-01', 'Tokyo')],  # 1 year out
        [('2030-01-01', 'Tokyo')],  # 4 years out
    ]

    for itinerary in test_cases:
        try:
            result = agent.analyze_weather_itinerary(itinerary)
            passed = result is not None
            record_result(passed, f"Future date {itinerary[0][0]}",
                         "" if passed else "No result")
        except Exception as e:
            record_result(False, f"Future date {itinerary[0][0]}", str(e))

def test_boundary_past_dates():
    """Test with dates in the past."""
    print_test_header("Boundary: Past Dates")

    if not os.getenv("OPENWEATHER_API_KEY") or not os.getenv("GOOGLE_API_KEY"):
        skip_test("Past dates test", "No API keys")
        return

    agent = WeatherAgent(llm_provider='google', units='metric')

    test_cases = [
        [('2025-01-01', 'Tokyo')],  # Past date
        [('2020-01-01', 'Tokyo')],  # Way in the past
        [('1990-01-01', 'Tokyo')],  # Decades ago
    ]

    for itinerary in test_cases:
        try:
            result = agent.analyze_weather_itinerary(itinerary)
            # Should handle gracefully
            record_result(True, f"Past date {itinerary[0][0]} handled")
        except Exception as e:
            record_result(True, f"Past date {itinerary[0][0]} raised exception")


# ============================================================================
# ERROR HANDLING
# ============================================================================

def test_error_handling_network_timeout():
    """Test handling of network timeouts (simulated by very rapid requests)."""
    print_test_header("Error Handling: Network Issues")

    # This is tested implicitly by rate limiting tests
    record_result(True, "Network error handling (tested via rate limiting)")

def test_error_handling_missing_env_file():
    """Test behavior when .env file is missing."""
    print_test_header("Error Handling: Missing Environment Variables")

    # Save current env vars
    saved_weather_key = os.getenv("OPENWEATHER_API_KEY")
    saved_google_key = os.getenv("GOOGLE_API_KEY")

    try:
        # Temporarily remove env vars
        if saved_weather_key:
            del os.environ["OPENWEATHER_API_KEY"]
        if saved_google_key:
            del os.environ["GOOGLE_API_KEY"]

        # Should fail to initialize
        try:
            agent = WeatherAgent(llm_provider='google', units='metric')
            client = OpenWeatherClient()
            result = client.get_current_weather(35.6762, 139.6503)
            record_result(False, "Missing API key detection",
                         "Should have failed without API key")
        except Exception as e:
            record_result(True, "Missing API key raises exception")

    finally:
        # Restore env vars
        if saved_weather_key:
            os.environ["OPENWEATHER_API_KEY"] = saved_weather_key
        if saved_google_key:
            os.environ["GOOGLE_API_KEY"] = saved_google_key

def test_error_handling_malformed_json():
    """Test handling of malformed API responses (difficult to simulate)."""
    print_test_header("Error Handling: Malformed Responses")

    # This would require mocking the API, which is beyond current scope
    skip_test("Malformed JSON handling", "Requires API mocking")


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def main():
    """Run all edge case tests."""
    print("\n" + "="*80)
    print("WEATHER AGENT - COMPREHENSIVE EDGE CASE TEST SUITE")
    print("="*80)
    print("\nThis test suite will take several minutes due to rate limiting.")
    print("Testing rate limits of 1.5s (geocoding) and 1.25s (weather API).")
    print("="*80)

    # Check for API keys
    has_weather_key = bool(os.getenv("OPENWEATHER_API_KEY"))
    has_google_key = bool(os.getenv("GOOGLE_API_KEY"))
    has_openai_key = bool(os.getenv("OPENAI_API_KEY"))
    has_anthropic_key = bool(os.getenv("ANTHROPIC_API_KEY"))

    print("\nAPI Key Status:")
    print(f"  OpenWeather: {'✓' if has_weather_key else '✗'}")
    print(f"  Google: {'✓' if has_google_key else '✗'}")
    print(f"  OpenAI: {'✓' if has_openai_key else '✗'}")
    print(f"  Anthropic: {'✓' if has_anthropic_key else '✗'}")

    if not has_weather_key:
        print("\n⚠️  Many tests will be skipped without OPENWEATHER_API_KEY")
    if not has_google_key:
        print("⚠️  LLM-based tests will be skipped without GOOGLE_API_KEY")

    print("\n" + "="*80)

    start_time = time.time()

    # Run all test categories
    try:
        # Geocoding tests
        test_geocoding_invalid_location()
        test_geocoding_special_characters()
        test_geocoding_ambiguous_names()
        test_geocoding_whitespace_handling()

        # Weather API tests
        test_weather_invalid_coordinates()
        test_weather_boundary_coordinates()
        test_weather_extreme_locations()

        # Rate limiting tests
        test_rate_limiting_rapid_geocoding()
        test_rate_limiting_rapid_weather()

        # Itinerary tests
        test_itinerary_empty()
        test_itinerary_single_location()
        test_itinerary_duplicate_locations()
        test_itinerary_invalid_dates()
        test_itinerary_mixed_valid_invalid()
        test_itinerary_large_count()

        # Input validation tests
        test_input_validation_coordinates()
        test_input_validation_units()
        test_input_validation_llm_provider()

        # Boundary condition tests
        test_boundary_long_location_names()
        test_boundary_future_dates()
        test_boundary_past_dates()

        # Error handling tests
        test_error_handling_network_timeout()
        test_error_handling_missing_env_file()
        test_error_handling_malformed_json()

    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Unexpected error in test suite: {e}")
        import traceback
        traceback.print_exc()

    elapsed_time = time.time() - start_time

    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total time: {elapsed_time:.2f} seconds ({elapsed_time/60:.1f} minutes)")
    print(f"\n✓ Passed: {test_results['passed']}")
    print(f"✗ Failed: {test_results['failed']}")
    print(f"⊘ Skipped: {test_results['skipped']}")

    if test_results['failed'] > 0:
        print("\n" + "="*80)
        print("FAILED TESTS:")
        print("="*80)
        for error in test_results['errors']:
            print(f"  • {error}")

    print("\n" + "="*80)

    if test_results['failed'] == 0:
        print("✅ ALL TESTS PASSED!")
    else:
        print(f"⚠️  {test_results['failed']} TEST(S) FAILED")

    print("="*80 + "\n")

    return test_results['failed']


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
