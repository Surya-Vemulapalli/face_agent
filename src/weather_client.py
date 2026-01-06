"""OpenWeather API client for weather data."""

import os
import requests
import time
from typing import Any, Dict, List, Optional
from datetime import datetime
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

logger = logging.getLogger(__name__)


class OpenWeatherClient:
    """Client for interacting with OpenWeather One Call API 3.0."""

    BASE_URL = "https://api.openweathermap.org/data/3.0/onecall"

    # Rate limiting: 1.25 seconds between API calls
    RATE_LIMIT_DELAY = 1.25
    _last_request_time = 0

    def __init__(self, api_key: Optional[str] = None):
        """Initialize the OpenWeather client.

        Args:
            api_key: OpenWeather API key. If not provided,
                    will try to get from OPENWEATHER_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenWeather API key is required. "
                "Provide it as argument or set OPENWEATHER_API_KEY env variable."
            )

    def _enforce_rate_limit(self):
        """Enforce rate limiting between API calls (1.25 seconds)."""
        current_time = time.time()
        time_since_last_request = current_time - OpenWeatherClient._last_request_time

        if time_since_last_request < self.RATE_LIMIT_DELAY:
            sleep_time = self.RATE_LIMIT_DELAY - time_since_last_request
            logger.info(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)

        OpenWeatherClient._last_request_time = time.time()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _make_request(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Make a request to OpenWeather API with retry logic.

        Args:
            params: Query parameters

        Returns:
            JSON response from API

        Raises:
            requests.HTTPError: If request fails after retries
        """
        # Enforce rate limiting
        self._enforce_rate_limit()

        params['appid'] = self.api_key

        response = requests.get(self.BASE_URL, params=params)
        response.raise_for_status()

        return response.json()

    def get_weather(
        self,
        latitude: float,
        longitude: float,
        exclude: Optional[List[str]] = None,
        units: str = "metric",
        lang: str = "en"
    ) -> Dict[str, Any]:
        """Get weather data for a specific location.

        Args:
            latitude: Location latitude (-90 to 90)
            longitude: Location longitude (-180 to 180)
            exclude: List of data sections to exclude.
                    Options: 'current', 'minutely', 'hourly', 'daily', 'alerts'
            units: Unit system - 'standard' (Kelvin), 'metric' (Celsius), or 'imperial' (Fahrenheit)
            lang: Language code for weather descriptions

        Returns:
            Weather data dictionary containing requested sections

        Example:
            >>> client = OpenWeatherClient()
            >>> weather = client.get_weather(37.7749, -122.4194, exclude=['minutely', 'hourly'])
            >>> print(weather['current']['temp'])
        """
        logger.info(f"Fetching weather for coordinates: ({latitude}, {longitude})")

        # Validate latitude and longitude
        if not -90 <= latitude <= 90:
            raise ValueError(f"Latitude must be between -90 and 90, got {latitude}")
        if not -180 <= longitude <= 180:
            raise ValueError(f"Longitude must be between -180 and 180, got {longitude}")

        # Build request parameters
        params = {
            'lat': latitude,
            'lon': longitude,
            'units': units,
            'lang': lang
        }

        # Add exclude parameter if provided
        if exclude:
            valid_excludes = {'current', 'minutely', 'hourly', 'daily', 'alerts'}
            invalid = set(exclude) - valid_excludes
            if invalid:
                logger.warning(f"Invalid exclude values: {invalid}. Valid options: {valid_excludes}")
            params['exclude'] = ','.join([e for e in exclude if e in valid_excludes])

        try:
            weather_data = self._make_request(params)
            logger.info(f"Successfully fetched weather data for ({latitude}, {longitude})")
            return weather_data

        except requests.HTTPError as e:
            logger.error(f"Error fetching weather data: {e}")
            logger.error(f"Response: {e.response.text if hasattr(e, 'response') else 'N/A'}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching weather data: {e}")
            raise

    def get_current_weather(
        self,
        latitude: float,
        longitude: float,
        units: str = "metric"
    ) -> Dict[str, Any]:
        """Get only current weather data for a location.

        Args:
            latitude: Location latitude
            longitude: Location longitude
            units: Unit system - 'standard', 'metric', or 'imperial'

        Returns:
            Current weather data dictionary
        """
        exclude = ['minutely', 'hourly', 'daily', 'alerts']
        weather_data = self.get_weather(latitude, longitude, exclude=exclude, units=units)
        return weather_data.get('current', {})

    def get_forecast(
        self,
        latitude: float,
        longitude: float,
        forecast_type: str = "daily",
        units: str = "metric"
    ) -> List[Dict[str, Any]]:
        """Get weather forecast for a location.

        Args:
            latitude: Location latitude
            longitude: Location longitude
            forecast_type: Type of forecast - 'hourly' (48h) or 'daily' (8 days)
            units: Unit system - 'standard', 'metric', or 'imperial'

        Returns:
            List of forecast data dictionaries
        """
        if forecast_type not in ['hourly', 'daily']:
            raise ValueError(f"forecast_type must be 'hourly' or 'daily', got {forecast_type}")

        # Exclude everything except the requested forecast type
        exclude = ['current', 'minutely', 'alerts']
        if forecast_type == 'daily':
            exclude.append('hourly')
        else:
            exclude.append('daily')

        weather_data = self.get_weather(latitude, longitude, exclude=exclude, units=units)
        return weather_data.get(forecast_type, [])

    def get_weather_alerts(
        self,
        latitude: float,
        longitude: float
    ) -> List[Dict[str, Any]]:
        """Get weather alerts for a location.

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            List of weather alert dictionaries
        """
        exclude = ['current', 'minutely', 'hourly', 'daily']
        weather_data = self.get_weather(latitude, longitude, exclude=exclude)
        return weather_data.get('alerts', [])

    def format_current_weather(self, current_data: Dict[str, Any], units: str = "metric") -> str:
        """Format current weather data into a readable string.

        Args:
            current_data: Current weather data from API
            units: Unit system used

        Returns:
            Formatted weather description
        """
        if not current_data:
            return "No current weather data available"

        temp_unit = "°C" if units == "metric" else ("°F" if units == "imperial" else "K")
        speed_unit = "m/s" if units in ["metric", "standard"] else "mph"

        # Extract key information
        temp = current_data.get('temp', 'N/A')
        feels_like = current_data.get('feels_like', 'N/A')
        humidity = current_data.get('humidity', 'N/A')
        pressure = current_data.get('pressure', 'N/A')
        wind_speed = current_data.get('wind_speed', 'N/A')

        weather_info = current_data.get('weather', [{}])[0]
        description = weather_info.get('description', 'N/A').capitalize()

        # Format timestamp
        dt = current_data.get('dt')
        time_str = datetime.fromtimestamp(dt).strftime('%Y-%m-%d %H:%M:%S') if dt else 'N/A'

        formatted = f"""Current Weather (as of {time_str}):
  Condition: {description}
  Temperature: {temp}{temp_unit} (Feels like: {feels_like}{temp_unit})
  Humidity: {humidity}%
  Pressure: {pressure} hPa
  Wind Speed: {wind_speed} {speed_unit}"""

        # Add optional fields if available
        if 'uvi' in current_data:
            formatted += f"\n  UV Index: {current_data['uvi']}"
        if 'visibility' in current_data:
            formatted += f"\n  Visibility: {current_data['visibility']} m"
        if 'clouds' in current_data:
            formatted += f"\n  Cloud Coverage: {current_data['clouds']}%"

        return formatted
