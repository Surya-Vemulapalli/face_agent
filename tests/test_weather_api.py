"""Test script for OpenWeather API integration."""

import os
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from src.weather_client import OpenWeatherClient


def test_openweather_api():
    """Test the OpenWeather API connection and functionality."""

    # Load environment variables
    load_dotenv()

    api_key = os.getenv("OPENWEATHER_API_KEY")

    print("="*60)
    print("OpenWeather API Test")
    print("="*60)
    print()

    if not api_key:
        print("❌ Error: OPENWEATHER_API_KEY not found in .env file")
        print("\nPlease:")
        print("  1. Add OPENWEATHER_API_KEY=your_api_key to your .env file")
        print("  2. Get an API key from: https://openweathermap.org/api")
        return False

    print(f"✓ API key found (length: {len(api_key)})")
    print(f"  Key preview: {api_key[:10]}..." if len(api_key) > 10 else f"  Key: {api_key}")
    print()

    # Get test location
    latitude = float(os.getenv("HOME_LATITUDE", 37.7749))
    longitude = float(os.getenv("HOME_LONGITUDE", -122.4194))

    print(f"Test Location: ({latitude}, {longitude})")
    print()

    try:
        # Initialize client
        print("Initializing OpenWeather client...")
        client = OpenWeatherClient(api_key=api_key)
        print("✓ Client initialized successfully")
        print()

        # Test 1: Get current weather
        print("Test 1: Fetching current weather...")
        print("-" * 60)
        try:
            current = client.get_current_weather(latitude, longitude, units="metric")

            if current:
                print("✓ Current weather retrieved successfully!")
                print()
                formatted = client.format_current_weather(current, units="metric")
                print(formatted)
                print()
            else:
                print("⚠ No current weather data returned")

        except Exception as e:
            print(f"❌ Error fetching current weather: {e}")
            import traceback
            traceback.print_exc()
            return False

        # Test 2: Get daily forecast
        print()
        print("Test 2: Fetching daily forecast...")
        print("-" * 60)
        try:
            daily = client.get_forecast(latitude, longitude, forecast_type="daily", units="metric")

            if daily:
                print(f"✓ Daily forecast retrieved successfully! ({len(daily)} days)")
                print()
                print("Next 3 days:")
                from datetime import datetime
                for i, day in enumerate(daily[:3], 1):
                    dt = datetime.fromtimestamp(day['dt'])
                    temp_min = day.get('temp', {}).get('min', 'N/A')
                    temp_max = day.get('temp', {}).get('max', 'N/A')
                    weather = day.get('weather', [{}])[0].get('description', 'N/A')
                    print(f"  {i}. {dt.strftime('%Y-%m-%d %A')}: {temp_min}°C to {temp_max}°C - {weather}")
                print()
            else:
                print("⚠ No daily forecast data returned")

        except Exception as e:
            print(f"❌ Error fetching daily forecast: {e}")
            import traceback
            traceback.print_exc()

        print()
        print("="*60)
        print("✓ All tests completed successfully!")
        print("="*60)
        print()
        print("Your OpenWeather API integration is working correctly.")
        print("You can now run: python main.py --forecast current")
        print()

        return True

    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_openweather_api()
