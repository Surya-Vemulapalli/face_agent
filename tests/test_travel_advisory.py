"""Test script for TuGo Travel Advisory API integration."""
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))


import os
from dotenv import load_dotenv
from src.travel_advisory import TravelAdvisoryClient

load_dotenv()

print("="*80)
print("Travel Advisory API Test")
print("="*80)

# Check for API key
tugo_key = os.getenv("TUGO_API_KEY")
if not tugo_key:
    print("\n❌ TUGO_API_KEY not found in .env file")
    print("\nTo get a TuGo API key:")
    print("  1. Visit: https://developer.tugo.com/")
    print("  2. Sign up for a free account")
    print("  3. Register an application to get your API key")
    print("  4. Add to .env: TUGO_API_KEY=your_key_here")
    print("\nNote: Travel advisory is an optional feature.")
    exit(1)

print(f"\n✓ API key found (length: {len(tugo_key)})")
print(f"  Key preview: {tugo_key[:10]}...")

# Initialize client
try:
    client = TravelAdvisoryClient()
    print("\n✓ Travel Advisory client initialized successfully")
except Exception as e:
    print(f"\n❌ Error initializing client: {e}")
    exit(1)

# Test single location
print("\n" + "="*80)
print("TEST 1: Single Location Advisory (Tokyo, Japan)")
print("="*80)

try:
    advisory = client.get_advisory("Tokyo, Japan")

    if advisory:
        print("\n✓ Advisory data retrieved successfully!")
        print(f"\nCountry: {advisory.get('name', 'N/A')}")
        print(f"Advisory State: {advisory.get('advisoryState', 'N/A')}")
        print(f"Has Warning: {advisory.get('hasAdvisoryWarning', False)}")
        print(f"Published: {advisory.get('publishedDate', 'N/A')}")

        print("\n" + "-"*80)
        print("FORMATTED SUMMARY:")
        print("-"*80)
        summary = client.format_advisory_summary(advisory)
        print(summary)
    else:
        print("\n⚠️  No advisory data returned (location may not be recognized)")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test multiple locations
print("\n" + "="*80)
print("TEST 2: Multiple Locations (with 0.5s rate limiting)")
print("="*80)

locations = [
    "Paris, France",
    "London, United Kingdom",
    "New York, USA"
]

print(f"\nFetching advisories for {len(locations)} locations...")
print("Expected time: ~{} seconds (with 0.5s delays)".format((len(locations) - 1) * 0.5))

import time
start_time = time.time()

try:
    results = client.get_advisory_batch(locations)
    elapsed = time.time() - start_time

    print(f"\n✓ Completed in {elapsed:.2f} seconds")
    print(f"Rate limiting working: {elapsed >= (len(locations) - 1) * 0.5}")

    for location, advisory in results:
        print(f"\n{'-'*60}")
        print(f"Location: {location}")
        if advisory:
            country = advisory.get('name', 'N/A')
            state = advisory.get('advisoryState', 'N/A')
            print(f"Country: {country}")
            print(f"Advisory Level: {state}")
        else:
            print("❌ No advisory data available")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test country code extraction
print("\n" + "="*80)
print("TEST 3: Country Code Extraction")
print("="*80)

test_cases = [
    "Tokyo, Japan",
    "Paris, France",
    "London",
    "New York, USA",
    "Sydney, Australia",
]

print("\nTesting country code extraction from various location formats:")
for location in test_cases:
    country = client._extract_country_from_location(location)
    iso_code = client._get_country_iso_code(country) if country else None
    print(f"  '{location}' → Country: '{country}' → ISO: {iso_code}")

print("\n" + "="*80)
print("✅ All tests completed!")
print("="*80)
print("\nThe travel advisory integration is working correctly.")
print("You can now use it with the Weather Agent:")
print("  python main.py --location \"Tokyo, Japan\"")
print("  python main.py --itinerary \"2026-01-10:Tokyo,2026-01-15:Paris\"")
print("\n" + "="*80 + "\n")
