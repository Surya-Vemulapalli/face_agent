"""Geocoding service using OpenStreetMap Nominatim API."""

import requests
import time
from typing import Optional, Tuple, Dict, Any, List
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


class GeocodingService:
    """Service for converting location names to coordinates using OpenStreetMap."""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

    # User agent is required by Nominatim's usage policy
    HEADERS = {
        'User-Agent': 'WeatherAgent/1.0 (Educational Project)'
    }

    # Rate limiting: 1.5 seconds between API calls
    RATE_LIMIT_DELAY = 1.5
    _last_request_time = 0

    def _enforce_rate_limit(self):
        """Enforce rate limiting between API calls (1.5 seconds)."""
        current_time = time.time()
        time_since_last_request = current_time - GeocodingService._last_request_time

        if time_since_last_request < self.RATE_LIMIT_DELAY:
            sleep_time = self.RATE_LIMIT_DELAY - time_since_last_request
            logger.info(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)

        GeocodingService._last_request_time = time.time()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def geocode(self, location: str) -> Optional[Tuple[float, float, str]]:
        """Convert a location name to coordinates.

        Args:
            location: Location name (e.g., "San Francisco, CA" or "New York")

        Returns:
            Tuple of (latitude, longitude, display_name) or None if not found

        Example:
            >>> service = GeocodingService()
            >>> result = service.geocode("San Francisco, CA")
            >>> print(result)
            (37.7749295, -122.4194155, 'San Francisco, California, United States')
        """
        logger.info(f"Geocoding location: {location}")

        # Enforce rate limiting
        self._enforce_rate_limit()

        try:
            params = {
                'q': location,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1
            }

            response = requests.get(
                self.NOMINATIM_URL,
                params=params,
                headers=self.HEADERS,
                timeout=10
            )
            response.raise_for_status()

            results = response.json()

            if not results:
                logger.warning(f"No results found for location: {location}")
                return None

            result = results[0]
            latitude = float(result['lat'])
            longitude = float(result['lon'])
            display_name = result.get('display_name', location)

            logger.info(f"Geocoded '{location}' to ({latitude}, {longitude})")
            return (latitude, longitude, display_name)

        except requests.RequestException as e:
            logger.error(f"Error geocoding location '{location}': {e}")
            return None
        except (KeyError, ValueError, IndexError) as e:
            logger.error(f"Error parsing geocoding response for '{location}': {e}")
            return None

    def geocode_batch(self, locations: List[str]) -> List[Optional[Tuple[float, float, str]]]:
        """Geocode multiple locations with rate limiting.

        Args:
            locations: List of location names

        Returns:
            List of geocoding results (same order as input)
        """
        logger.info(f"Batch geocoding {len(locations)} locations")
        results = []

        for i, location in enumerate(locations):
            logger.info(f"Geocoding location {i+1}/{len(locations)}: {location}")
            result = self.geocode(location)
            results.append(result)

        return results

    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[str]:
        """Convert coordinates to a location name.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            Location name or None if not found

        Example:
            >>> service = GeocodingService()
            >>> name = service.reverse_geocode(37.7749, -122.4194)
            >>> print(name)
            'San Francisco, California, United States'
        """
        logger.info(f"Reverse geocoding: ({latitude}, {longitude})")

        try:
            url = "https://nominatim.openstreetmap.org/reverse"
            params = {
                'lat': latitude,
                'lon': longitude,
                'format': 'json',
                'addressdetails': 1
            }

            response = requests.get(
                url,
                params=params,
                headers=self.HEADERS,
                timeout=10
            )
            response.raise_for_status()

            result = response.json()
            display_name = result.get('display_name')

            logger.info(f"Reverse geocoded ({latitude}, {longitude}) to '{display_name}'")
            return display_name

        except requests.RequestException as e:
            logger.error(f"Error reverse geocoding ({latitude}, {longitude}): {e}")
            return None
        except (KeyError, ValueError) as e:
            logger.error(f"Error parsing reverse geocoding response: {e}")
            return None

    def get_location_details(self, location: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a location.

        Args:
            location: Location name

        Returns:
            Dictionary with location details or None if not found

        Example:
            >>> service = GeocodingService()
            >>> details = service.get_location_details("Paris, France")
            >>> print(details['country'])
            'France'
        """
        logger.info(f"Getting location details for: {location}")

        try:
            params = {
                'q': location,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1
            }

            response = requests.get(
                self.NOMINATIM_URL,
                params=params,
                headers=self.HEADERS,
                timeout=10
            )
            response.raise_for_status()

            results = response.json()

            if not results:
                return None

            result = results[0]

            details = {
                'latitude': float(result['lat']),
                'longitude': float(result['lon']),
                'display_name': result.get('display_name'),
                'type': result.get('type'),
                'importance': result.get('importance'),
                'address': result.get('address', {})
            }

            return details

        except Exception as e:
            logger.error(f"Error getting location details for '{location}': {e}")
            return None
