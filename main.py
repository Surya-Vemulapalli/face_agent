"""Main entry point for the Weather Agent."""

import argparse
import os
import sys
from dotenv import load_dotenv

from src.weather_agent import WeatherAgent


def main():
    """Run the Weather Agent with LLM-powered analysis."""
    parser = argparse.ArgumentParser(
        description="Weather Agent - AI-powered weather analysis with recommendations"
    )
    parser.add_argument(
        "--lat",
        type=float,
        help="Latitude for weather lookup (overrides HOME_LATITUDE from .env)"
    )
    parser.add_argument(
        "--lon",
        type=float,
        help="Longitude for weather lookup (overrides HOME_LONGITUDE from .env)"
    )
    parser.add_argument(
        "--location",
        type=str,
        help="Location name (e.g., 'San Francisco, CA', 'Tokyo', 'Paris, France'). Will be geocoded to coordinates."
    )
    parser.add_argument(
        "--itinerary",
        type=str,
        help="Multiple date-location pairs in format: 'date1:location1,date2:location2' (e.g., '2024-01-15:Tokyo,2024-01-20:Paris,2024-01-25:New York')"
    )
    parser.add_argument(
        "--units",
        type=str,
        choices=["standard", "metric", "imperial"],
        default="metric",
        help="Unit system: standard (Kelvin), metric (Celsius), imperial (Fahrenheit) (default: metric)"
    )
    parser.add_argument(
        "--llm",
        type=str,
        choices=["openai", "anthropic", "google"],
        default="google",
        help="LLM provider to use for analysis (default: google)"
    )
    parser.add_argument(
        "--model",
        type=str,
        help="Specific model to use (e.g., 'gpt-4', 'claude-3-5-sonnet-20241022')"
    )

    args = parser.parse_args()

    # Load environment variables
    load_dotenv()

    # Parse itinerary if provided
    itinerary = None
    if args.itinerary:
        try:
            itinerary = []
            pairs = args.itinerary.split(',')
            for pair in pairs:
                date_str, location = pair.strip().split(':')
                itinerary.append((date_str.strip(), location.strip()))
        except Exception as e:
            print(f"❌ Error parsing itinerary: {e}")
            print("Format should be: 'date1:location1,date2:location2'")
            print("Example: '2024-01-15:Tokyo,2024-01-20:Paris'")
            sys.exit(1)

    # Get location (for single location mode)
    latitude = args.lat if args.lat is not None else float(os.getenv("HOME_LATITUDE", 37.7749))
    longitude = args.lon if args.lon is not None else float(os.getenv("HOME_LONGITUDE", -122.4194))
    location_name = args.location

    print(f"\n{'='*80}")
    print("🌤️  Weather Agent - AI-Powered Weather Analysis")
    print(f"{'='*80}")
    if itinerary:
        print(f"Mode: Multi-location itinerary ({len(itinerary)} locations)")
    else:
        print(f"Location: {location_name or f'({latitude}, {longitude})'}")
    print(f"Units: {args.units}")
    print(f"LLM: {args.llm}")
    print(f"{'='*80}\n")

    # Check for required API keys
    weather_key = os.getenv("OPENWEATHER_API_KEY")
    if not weather_key:
        print("❌ Error: OPENWEATHER_API_KEY not found in .env file")
        print("\nPlease add your OpenWeather API key to .env:")
        print("  OPENWEATHER_API_KEY=your_key_here")
        sys.exit(1)

    if args.llm == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            print("❌ Error: OPENAI_API_KEY not found in .env file")
            print("\nPlease add your OpenAI API key to .env:")
            print("  OPENAI_API_KEY=your_key_here")
            print("\nGet a key at: https://platform.openai.com/api-keys")
            sys.exit(1)
    elif args.llm == "anthropic":
        if not os.getenv("ANTHROPIC_API_KEY"):
            print("❌ Error: ANTHROPIC_API_KEY not found in .env file")
            print("\nPlease add your Anthropic API key to .env:")
            print("  ANTHROPIC_API_KEY=your_key_here")
            print("\nGet a key at: https://console.anthropic.com/")
            sys.exit(1)
    elif args.llm == "google":
        if not os.getenv("GOOGLE_API_KEY"):
            print("❌ Error: GOOGLE_API_KEY not found in .env file")
            print("\nPlease add your Google API key to .env:")
            print("  GOOGLE_API_KEY=your_key_here")
            print("\nGet a key at: https://makersuite.google.com/app/apikey")
            sys.exit(1)

    # Check for optional TuGo Travel Advisory API key
    has_tugo_key = bool(os.getenv("TUGO_API_KEY"))
    if has_tugo_key:
        print("🌍 Travel advisory enabled (TuGo API)")
    else:
        print("ℹ️  Travel advisory disabled (no TUGO_API_KEY found - optional feature)")

    # Initialize agent
    try:
        agent = WeatherAgent(
            llm_provider=args.llm,
            llm_model=args.model,
            units=args.units,
            enable_travel_advisory=has_tugo_key
        )
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        print("\nPlease check:")
        print("  1. Your .env file contains valid API keys")
        print("  2. All required packages are installed (run: pip install -r requirements.txt)")
        sys.exit(1)

    # Get weather analysis
    try:
        # Multi-location itinerary mode
        if itinerary:
            print("📍 Processing itinerary...")
            print(f"   Geocoding {len(itinerary)} locations (1.5s delay between each)...")
            print(f"   Fetching weather data (1.25s delay between each)...")
            print("🤖 Analyzing with AI...\n")

            analysis = agent.analyze_weather_itinerary(itinerary)
        # Single location name
        elif location_name:
            print(f"📍 Geocoding location: {location_name}...")
            print("🔍 Fetching weather data...")
            print("🤖 Analyzing with AI...\n")

            analysis = agent.analyze_weather_by_location(location_name)
        # Single coordinates
        else:
            print("🔍 Fetching weather data...")
            print("🤖 Analyzing with AI...\n")

            analysis = agent.analyze_weather(
                latitude=latitude,
                longitude=longitude,
                location_name=None
            )

        print(analysis)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        print("\nPlease check:")
        print("  1. Your OpenWeather API key is valid")
        print("  2. You have an active subscription for One Call API 3.0")
        print("  3. Your coordinates are valid")
        print("  4. Your LLM API key is valid")
        sys.exit(1)

    print(f"\n{'='*80}")
    print("✅ Analysis complete!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()
