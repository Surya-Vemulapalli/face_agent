"""Test script for geocoding functionality."""
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))


from src.geocoding import GeocodingService


def test_geocoding():
    """Test the geocoding service with various locations."""

    print("="*80)
    print("GEOCODING SERVICE TEST")
    print("="*80)
    print()

    geocoder = GeocodingService()

    # Test locations
    test_locations = [
        "San Francisco, CA",
        "New York",
        "Tokyo, Japan",
        "Paris, France",
        "London",
        "Sydney, Australia",
        "Mumbai, India",
        "Cairo, Egypt"
    ]

    print("Testing geocoding for various cities:")
    print("-" * 80)

    for location in test_locations:
        result = geocoder.geocode(location)

        if result:
            lat, lon, display_name = result
            print(f"✓ {location}")
            print(f"  Coordinates: ({lat:.4f}, {lon:.4f})")
            print(f"  Full Name: {display_name}")
        else:
            print(f"✗ {location} - Could not geocode")

        print()

    # Test reverse geocoding
    print("="*80)
    print("REVERSE GEOCODING TEST")
    print("="*80)
    print()

    test_coords = [
        (37.7749, -122.4194, "San Francisco"),
        (40.7128, -74.0060, "New York"),
        (35.6762, 139.6503, "Tokyo")
    ]

    for lat, lon, expected_name in test_coords:
        result = geocoder.reverse_geocode(lat, lon)

        if result:
            print(f"✓ ({lat}, {lon})")
            print(f"  Location: {result}")
            print(f"  Expected: {expected_name}")
        else:
            print(f"✗ ({lat}, {lon}) - Could not reverse geocode")

        print()

    print("="*80)
    print("✓ Geocoding tests completed!")
    print("="*80)


if __name__ == "__main__":
    test_geocoding()
