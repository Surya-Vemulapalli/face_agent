"""TuGo Travel Advisory API client for travel safety information."""

import os
import requests
import time
from typing import Optional, Dict, Any
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


class TravelAdvisoryClient:
    """Client for interacting with TuGo Travel Advisory API."""

    BASE_URL = "https://api.tugo.com/v1/travelsafe/countries"

    # Rate limiting: 0.5 seconds between API calls (as requested)
    RATE_LIMIT_DELAY = 0.5
    _last_request_time = 0

    # Country name to ISO code mapping (common countries)
    COUNTRY_ISO_CODES = {
        # North America
        "united states": "US", "usa": "US", "united states of america": "US",
        "canada": "CA",
        "mexico": "MX",

        # Europe
        "united kingdom": "GB", "uk": "GB", "britain": "GB", "england": "GB",
        "france": "FR",
        "germany": "DE",
        "italy": "IT",
        "spain": "ES",
        "netherlands": "NL", "holland": "NL",
        "belgium": "BE",
        "switzerland": "CH",
        "austria": "AT",
        "portugal": "PT",
        "greece": "GR",
        "poland": "PL",
        "czech republic": "CZ", "czechia": "CZ",
        "ireland": "IE",
        "denmark": "DK",
        "sweden": "SE",
        "norway": "NO",
        "finland": "FI",
        "iceland": "IS",

        # Asia
        "japan": "JP",
        "china": "CN",
        "south korea": "KR", "korea": "KR",
        "india": "IN",
        "thailand": "TH",
        "singapore": "SG",
        "malaysia": "MY",
        "indonesia": "ID",
        "philippines": "PH",
        "vietnam": "VN",
        "taiwan": "TW",
        "hong kong": "HK",

        # Oceania
        "australia": "AU",
        "new zealand": "NZ",

        # Middle East
        "united arab emirates": "AE", "uae": "AE", "dubai": "AE",
        "israel": "IL",
        "saudi arabia": "SA",
        "turkey": "TR",

        # South America
        "brazil": "BR",
        "argentina": "AR",
        "chile": "CL",
        "peru": "PE",
        "colombia": "CO",

        # Africa
        "south africa": "ZA",
        "egypt": "EG",
        "morocco": "MA",
        "kenya": "KE",
    }

    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Travel Advisory client.

        Args:
            api_key: TuGo API key. If not provided,
                    will try to get from TUGO_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("TUGO_API_KEY")
        if not self.api_key:
            raise ValueError(
                "TuGo API key is required. "
                "Provide it as argument or set TUGO_API_KEY env variable."
            )

    def _enforce_rate_limit(self):
        """Enforce rate limiting between API calls (0.5 seconds)."""
        current_time = time.time()
        time_since_last_request = current_time - TravelAdvisoryClient._last_request_time

        if time_since_last_request < self.RATE_LIMIT_DELAY:
            sleep_time = self.RATE_LIMIT_DELAY - time_since_last_request
            logger.info(f"Travel Advisory rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)

        TravelAdvisoryClient._last_request_time = time.time()

    def _extract_country_from_location(self, location_name: str) -> Optional[str]:
        """Extract country name from location string.

        Args:
            location_name: Location string (e.g., "Tokyo, Japan" or "Paris, France")

        Returns:
            Country name or None if not found
        """
        if not location_name:
            return None

        # Split by comma and take the last part (usually the country)
        parts = [p.strip() for p in location_name.split(',')]

        if len(parts) >= 2:
            # Last part is likely the country
            return parts[-1].lower()
        elif len(parts) == 1:
            # Single word - might be a country name
            return parts[0].lower()

        return None

    def _get_country_iso_code(self, country_name: str) -> Optional[str]:
        """Get ISO country code from country name.

        Args:
            country_name: Country name (e.g., "Japan", "France")

        Returns:
            ISO country code (e.g., "JP", "FR") or None if not found
        """
        if not country_name:
            return None

        country_lower = country_name.lower().strip()

        # Direct lookup
        if country_lower in self.COUNTRY_ISO_CODES:
            return self.COUNTRY_ISO_CODES[country_lower]

        # Try to match if input is already an ISO code
        if len(country_lower) == 2 and country_lower.isalpha():
            return country_lower.upper()

        logger.warning(f"Could not find ISO code for country: {country_name}")
        return None

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def get_advisory(
        self,
        location_name: str
    ) -> Optional[Dict[str, Any]]:
        """Get travel advisory for a location.

        Args:
            location_name: Location name (e.g., "Tokyo, Japan", "Paris, France")

        Returns:
            Travel advisory data dictionary or None if not available

        Example:
            >>> client = TravelAdvisoryClient()
            >>> advisory = client.get_advisory("Tokyo, Japan")
            >>> print(advisory['advisoryState'])
        """
        logger.info(f"Fetching travel advisory for: {location_name}")

        # Extract country from location name
        country_name = self._extract_country_from_location(location_name)
        if not country_name:
            logger.warning(f"Could not extract country from location: {location_name}")
            return None

        # Get ISO country code
        country_code = self._get_country_iso_code(country_name)
        if not country_code:
            logger.warning(f"Could not find ISO code for country: {country_name}")
            return None

        # Enforce rate limiting
        self._enforce_rate_limit()

        try:
            headers = {
                'X-Auth-API-Key': self.api_key,
                'Content-Type': 'application/json'
            }

            url = f"{self.BASE_URL}/{country_code}"

            response = requests.get(
                url,
                headers=headers,
                timeout=20
            )
            response.raise_for_status()

            data = response.json()
            logger.info(f"Successfully fetched travel advisory for {location_name} ({country_code})")

            return data

        except requests.HTTPError as e:
            logger.error(f"Error fetching travel advisory for '{location_name}': {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response: {e.response.text}")
            return None
        except requests.RequestException as e:
            logger.error(f"Network error fetching travel advisory for '{location_name}': {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching travel advisory for '{location_name}': {e}")
            return None

    def format_advisory_summary(self, advisory_data: Dict[str, Any]) -> str:
        """Format travel advisory data into a readable summary.

        Args:
            advisory_data: Raw advisory data from API

        Returns:
            Formatted string summary of key advisory information
        """
        if not advisory_data:
            return "No travel advisory data available."

        parts = []

        # Country name
        country_name = advisory_data.get('name', 'Unknown Country')
        parts.append(f"**{country_name}**")

        # Advisory state and warning
        advisory_state = advisory_data.get('advisoryState', 'Unknown')
        has_warning = advisory_data.get('hasAdvisoryWarning', False)

        if has_warning:
            parts.append(f"⚠️ Advisory Level: {advisory_state} (WARNING)")
        else:
            parts.append(f"Advisory Level: {advisory_state}")

        # Advisory text (brief excerpt)
        advisory_text = advisory_data.get('advisoryText', '')
        if advisory_text:
            # Take first 300 characters
            excerpt = advisory_text[:300] + "..." if len(advisory_text) > 300 else advisory_text
            parts.append(f"\n{excerpt}")

        # Safety information (if available)
        safety = advisory_data.get('safety', {})
        if safety and isinstance(safety, dict):
            general_safety = safety.get('general', '')
            if general_safety:
                excerpt = general_safety[:200] + "..." if len(general_safety) > 200 else general_safety
                parts.append(f"\n**Safety Notes:** {excerpt}")

        # Entry requirements (if available)
        entry_exit = advisory_data.get('entryExitRequirement', {})
        if entry_exit and isinstance(entry_exit, dict):
            visa_info = entry_exit.get('visaInformation', '')
            if visa_info:
                excerpt = visa_info[:200] + "..." if len(visa_info) > 200 else visa_info
                parts.append(f"\n**Entry Requirements:** {excerpt}")

        # Health information (if available)
        health = advisory_data.get('health', {})
        if health and isinstance(health, dict):
            vaccines = health.get('vaccinations', '')
            if vaccines:
                excerpt = vaccines[:200] + "..." if len(vaccines) > 200 else vaccines
                parts.append(f"\n**Health:** {excerpt}")

        # Published date
        published_date = advisory_data.get('publishedDate', '')
        if published_date:
            parts.append(f"\n*Last updated: {published_date}*")

        return "\n".join(parts)

    def get_advisory_batch(
        self,
        location_names: list
    ) -> list:
        """Get travel advisories for multiple locations with rate limiting.

        Args:
            location_names: List of location names

        Returns:
            List of tuples (location_name, advisory_data)
        """
        logger.info(f"Fetching travel advisories for {len(location_names)} locations")

        results = []

        for location in location_names:
            advisory = self.get_advisory(location)
            results.append((location, advisory))

        return results
