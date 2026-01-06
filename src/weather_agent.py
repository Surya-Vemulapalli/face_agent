"""LLM-powered weather agent for analyzing weather and providing recommendations."""

import os
import logging
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from .weather_client import OpenWeatherClient
from .geocoding import GeocodingService
from .travel_advisory import TravelAdvisoryClient

logger = logging.getLogger(__name__)


class WeatherAgent:
    """Agent that fetches weather data and provides AI-powered analysis and recommendations."""

    def __init__(
        self,
        llm_provider: str = "anthropic",
        llm_model: Optional[str] = None,
        units: str = "metric",
        enable_travel_advisory: bool = True
    ):
        """Initialize the weather agent.

        Args:
            llm_provider: LLM provider - "openai" or "anthropic"
            llm_model: Model name (uses defaults if not provided)
            units: Unit system - "metric", "imperial", or "standard"
            enable_travel_advisory: Whether to fetch travel advisories (requires TUGO_API_KEY)
        """
        self.weather_client = OpenWeatherClient()
        self.geocoding = GeocodingService()
        self.units = units
        self.enable_travel_advisory = enable_travel_advisory

        # Initialize travel advisory client if enabled
        self.travel_advisory = None
        if enable_travel_advisory:
            try:
                self.travel_advisory = TravelAdvisoryClient()
                logger.info("Travel advisory service enabled")
            except ValueError as e:
                logger.warning(f"Travel advisory disabled: {e}")
                self.enable_travel_advisory = False

        # Initialize LLM
        if llm_provider == "openai":
            model = llm_model or "gpt-4"
            self.llm = ChatOpenAI(
                model=model,
                api_key=os.getenv("OPENAI_API_KEY")
            )
        elif llm_provider == "anthropic":
            model = llm_model or "claude-3-5-sonnet-20241022"
            self.llm = ChatAnthropic(
                model=model,
                api_key=os.getenv("ANTHROPIC_API_KEY")
            )
        elif llm_provider == "google":
            model = llm_model or "models/gemini-2.5-flash"
            self.llm = ChatGoogleGenerativeAI(
                model=model,
                google_api_key=os.getenv("GOOGLE_API_KEY")
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}. Choose 'openai', 'anthropic', or 'google'.")

        logger.info(f"Weather agent initialized with {llm_provider} ({model})")

    def analyze_weather_by_location(
        self,
        location: str
    ) -> str:
        """Fetch weather data for a location name and provide AI-powered analysis.

        This method:
        1. Uses OpenStreetMap to geocode the location name to coordinates
        2. Makes a SINGLE API call to OpenWeather to get all weather data
        3. Fetches travel advisory (if enabled)
        4. Uses the LLM to analyze and provide recommendations

        Args:
            location: Location name (e.g., "San Francisco, CA", "New York", "Paris, France")

        Returns:
            Formatted analysis with temperatures, weather conditions, and precautions

        Example:
            >>> agent = WeatherAgent()
            >>> analysis = agent.analyze_weather_by_location("Tokyo, Japan")
            >>> print(analysis)
        """
        logger.info(f"Analyzing weather for location: {location}")

        # Step 1: Geocode location to coordinates
        geocode_result = self.geocoding.geocode(location)

        if not geocode_result:
            return f"❌ Error: Could not find coordinates for location '{location}'. Please check the spelling or try a different format (e.g., 'City, State' or 'City, Country')."

        latitude, longitude, display_name = geocode_result

        logger.info(f"Geocoded '{location}' to ({latitude}, {longitude}) - {display_name}")

        # Step 2: Fetch travel advisory if enabled
        travel_advisory_data = None
        if self.enable_travel_advisory and self.travel_advisory:
            logger.info("Fetching travel advisory...")
            travel_advisory_data = self.travel_advisory.get_advisory(display_name)

        # Step 3: Analyze weather using coordinates
        return self.analyze_weather(
            latitude=latitude,
            longitude=longitude,
            location_name=display_name,
            travel_advisory_data=travel_advisory_data
        )

    def analyze_weather(
        self,
        latitude: float,
        longitude: float,
        location_name: Optional[str] = None,
        travel_advisory_data: Optional[Dict[str, Any]] = None
    ) -> str:
        """Fetch weather data and provide AI-powered analysis.

        This method makes a SINGLE API call to OpenWeather to get all necessary data,
        then uses the LLM to analyze it and provide recommendations.

        Args:
            latitude: Location latitude
            longitude: Location longitude
            location_name: Human-readable location name (optional)
            travel_advisory_data: Travel advisory data (optional)

        Returns:
            Formatted analysis with temperatures, weather conditions, and precautions
        """
        logger.info(f"Analyzing weather for location: ({latitude}, {longitude})")

        # SINGLE API CALL - Get all weather data at once
        try:
            weather_data = self.weather_client.get_weather(
                latitude=latitude,
                longitude=longitude,
                exclude=['minutely'],  # Exclude minutely to reduce response size
                units=self.units
            )
        except Exception as e:
            logger.error(f"Error fetching weather data: {e}")
            return f"Error fetching weather data: {e}"

        # Extract key information for LLM analysis
        weather_summary = self._extract_weather_summary(weather_data, location_name)

        # Add travel advisory to summary if available
        if travel_advisory_data:
            advisory_summary = self.travel_advisory.format_advisory_summary(travel_advisory_data)
            weather_summary += f"\n\n=== TRAVEL ADVISORY ===\n{advisory_summary}\n"

        # Use LLM to analyze and provide recommendations
        analysis = self._get_llm_analysis(weather_summary, has_travel_advisory=bool(travel_advisory_data))

        return analysis

    def _extract_weather_summary(
        self,
        weather_data: Dict[str, Any],
        location_name: Optional[str]
    ) -> str:
        """Extract key weather information for LLM analysis.

        Args:
            weather_data: Raw weather data from API
            location_name: Location name

        Returns:
            Formatted weather summary string
        """
        temp_unit = "°C" if self.units == "metric" else ("°F" if self.units == "imperial" else "K")
        speed_unit = "m/s" if self.units in ["metric", "standard"] else "mph"

        summary_parts = []

        # Location and timezone
        location = location_name or f"({weather_data.get('lat')}, {weather_data.get('lon')})"
        timezone = weather_data.get('timezone', 'UTC')
        summary_parts.append(f"Location: {location}")
        summary_parts.append(f"Timezone: {timezone}")
        summary_parts.append("")

        # Current weather
        if 'current' in weather_data:
            current = weather_data['current']
            dt = datetime.fromtimestamp(current['dt'])

            summary_parts.append("=== CURRENT WEATHER ===")
            summary_parts.append(f"Time: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
            summary_parts.append(f"Temperature: {current.get('temp', 'N/A')}{temp_unit}")
            summary_parts.append(f"Feels Like: {current.get('feels_like', 'N/A')}{temp_unit}")
            summary_parts.append(f"Condition: {current.get('weather', [{}])[0].get('description', 'N/A').capitalize()}")
            summary_parts.append(f"Humidity: {current.get('humidity', 'N/A')}%")
            summary_parts.append(f"Wind Speed: {current.get('wind_speed', 'N/A')} {speed_unit}")
            summary_parts.append(f"UV Index: {current.get('uvi', 'N/A')}")
            summary_parts.append(f"Visibility: {current.get('visibility', 'N/A')} meters")
            summary_parts.append(f"Cloud Coverage: {current.get('clouds', 'N/A')}%")

            if 'rain' in current:
                summary_parts.append(f"Rain (1h): {current['rain'].get('1h', 0)} mm")
            if 'snow' in current:
                summary_parts.append(f"Snow (1h): {current['snow'].get('1h', 0)} mm")

            summary_parts.append("")

        # Hourly forecast (next 12 hours)
        if 'hourly' in weather_data:
            summary_parts.append("=== NEXT 12 HOURS ===")
            for i, hour in enumerate(weather_data['hourly'][:12]):
                dt = datetime.fromtimestamp(hour['dt'])
                temp = hour.get('temp', 'N/A')
                condition = hour.get('weather', [{}])[0].get('description', 'N/A')
                pop = hour.get('pop', 0) * 100  # Probability of precipitation

                summary_parts.append(
                    f"{dt.strftime('%H:%M')}: {temp}{temp_unit}, {condition}, "
                    f"Rain chance: {pop:.0f}%"
                )
            summary_parts.append("")

        # Daily forecast (next 7 days)
        if 'daily' in weather_data:
            summary_parts.append("=== 7-DAY FORECAST ===")
            for day in weather_data['daily'][:7]:
                dt = datetime.fromtimestamp(day['dt'])
                temp_min = day.get('temp', {}).get('min', 'N/A')
                temp_max = day.get('temp', {}).get('max', 'N/A')
                condition = day.get('weather', [{}])[0].get('description', 'N/A')
                pop = day.get('pop', 0) * 100

                summary_parts.append(
                    f"{dt.strftime('%a %m/%d')}: {temp_min}-{temp_max}{temp_unit}, "
                    f"{condition}, Rain: {pop:.0f}%"
                )
            summary_parts.append("")

        # Weather alerts
        if 'alerts' in weather_data and weather_data['alerts']:
            summary_parts.append("=== WEATHER ALERTS ===")
            for alert in weather_data['alerts']:
                summary_parts.append(f"⚠️  {alert.get('event', 'Alert')}")
                summary_parts.append(f"Description: {alert.get('description', 'N/A')}")
                start = datetime.fromtimestamp(alert.get('start', 0))
                end = datetime.fromtimestamp(alert.get('end', 0))
                summary_parts.append(f"Valid: {start.strftime('%m/%d %H:%M')} - {end.strftime('%m/%d %H:%M')}")
                summary_parts.append("")

        return "\n".join(summary_parts)

    def _get_llm_analysis(self, weather_summary: str, has_travel_advisory: bool = False) -> str:
        """Use LLM to analyze weather data and provide recommendations.

        Args:
            weather_summary: Formatted weather summary
            has_travel_advisory: Whether travel advisory data is included

        Returns:
            AI-generated analysis and recommendations
        """
        system_prompt = """You are a helpful weather and travel analyst assistant. Your job is to analyze weather data and travel advisories to provide clear, actionable advice.

Based on the data provided, you should:

1. **Temperature Summary**: Summarize current and upcoming temperatures, highlighting any significant changes or extreme temperatures.

2. **Inclement Weather**: Identify any severe or challenging weather conditions such as:
   - Heavy rain or storms
   - Snow or ice
   - High winds
   - Extreme temperatures (heat or cold)
   - Poor visibility
   - Weather alerts

3. **Travel Advisory** (if provided): Summarize key safety concerns, entry requirements, health recommendations, and any warnings for the destination.

4. **Precautions and Recommendations**: Provide specific, practical advice such as:
   - What to wear (clothing recommendations)
   - Travel considerations (driving conditions, delays, safety)
   - Outdoor activity advice
   - Health precautions (hydration, sun protection, cold protection, vaccinations)
   - Safety measures for severe weather and travel risks
   - Entry requirements (visa, passport)

Be concise but thorough. Focus on actionable insights that help people plan their day, week, or trip."""

        if has_travel_advisory:
            format_template = """
## 📊 Temperature Summary
[Your temperature analysis here]

## ⚠️ Inclement Weather & Alerts
[Any severe weather conditions or alerts - or "No significant inclement weather expected" if conditions are good]

## 🌍 Travel Advisory
[Summary of travel safety level, key warnings, and important travel information]

## 🛡️ Precautions & Recommendations
[Your practical advice here, organized by category if needed, including both weather and travel safety]

## 📅 Week Outlook
[Brief summary of the week ahead]
"""
        else:
            format_template = """
## 📊 Temperature Summary
[Your temperature analysis here]

## ⚠️ Inclement Weather & Alerts
[Any severe weather conditions or alerts - or "No significant inclement weather expected" if conditions are good]

## 🛡️ Precautions & Recommendations
[Your practical advice here, organized by category if needed]

## 📅 Week Outlook
[Brief summary of the week ahead]
"""

        user_prompt = f"""Please analyze the following data and provide a comprehensive report:

{weather_summary}

Provide your analysis in the following format:{format_template}
"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]

        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"Error getting LLM analysis: {e}")
            return f"Error analyzing weather: {e}\n\nRaw weather data:\n{weather_summary}"

    def analyze_weather_itinerary(
        self,
        itinerary: List[Tuple[str, str]]
    ) -> str:
        """Analyze weather for multiple date-location pairs.

        This method:
        1. Geocodes all locations with 1.5 second delays between calls
        2. Fetches weather data for each location with 1.25 second delays
        3. Fetches travel advisories for each location with 0.5 second delays (if enabled)
        4. Uses a SINGLE LLM call to analyze all data together (minimizes LLM calls)

        Args:
            itinerary: List of (date, location) tuples
                      e.g., [("2024-01-15", "Tokyo"), ("2024-01-20", "Paris")]

        Returns:
            Formatted analysis for all locations
        """
        logger.info(f"Analyzing weather itinerary with {len(itinerary)} locations")

        # Step 1: Geocode all locations (with 1.5s delays)
        logger.info("Step 1: Geocoding all locations...")
        locations = [location for _, location in itinerary]
        geocode_results = self.geocoding.geocode_batch(locations)

        # Step 2: Fetch weather for all locations (with 1.25s delays)
        logger.info("Step 2: Fetching weather data for all locations...")
        weather_results = []
        for i, ((date, location), geocode_result) in enumerate(zip(itinerary, geocode_results)):
            if not geocode_result:
                weather_results.append({
                    'date': date,
                    'location': location,
                    'error': f"Could not geocode location '{location}'"
                })
                continue

            latitude, longitude, display_name = geocode_result

            try:
                weather_data = self.weather_client.get_weather(
                    latitude=latitude,
                    longitude=longitude,
                    exclude=['minutely'],
                    units=self.units
                )
                weather_results.append({
                    'date': date,
                    'location': display_name,
                    'coordinates': (latitude, longitude),
                    'weather_data': weather_data
                })
            except Exception as e:
                logger.error(f"Error fetching weather for {location}: {e}")
                weather_results.append({
                    'date': date,
                    'location': display_name,
                    'error': f"Error fetching weather: {e}"
                })

        # Step 3: Fetch travel advisories for all locations (with 0.5s delays)
        if self.enable_travel_advisory and self.travel_advisory:
            logger.info("Step 3: Fetching travel advisories for all locations...")
            display_names = [r.get('location', '') for r in weather_results if 'location' in r and 'error' not in r]
            advisory_results = self.travel_advisory.get_advisory_batch(display_names)

            # Match advisories back to weather results
            advisory_map = {loc: adv for loc, adv in advisory_results}
            for result in weather_results:
                if 'location' in result and result['location'] in advisory_map:
                    result['travel_advisory'] = advisory_map[result['location']]

        # Step 4: Extract summaries for all locations
        logger.info("Step 4: Extracting weather summaries...")
        combined_summary = self._extract_itinerary_summary(weather_results)

        # Step 5: Single LLM call to analyze all locations together
        logger.info("Step 5: Analyzing all locations with LLM (single call)...")
        has_advisories = any('travel_advisory' in r and r['travel_advisory'] for r in weather_results)
        analysis = self._get_itinerary_llm_analysis(combined_summary, has_travel_advisory=has_advisories)

        return analysis

    def _extract_itinerary_summary(
        self,
        weather_results: List[Dict[str, Any]]
    ) -> str:
        """Extract weather summaries for all itinerary entries.

        Args:
            weather_results: List of weather data for each location

        Returns:
            Combined weather summary string
        """
        temp_unit = "°C" if self.units == "metric" else ("°F" if self.units == "imperial" else "K")
        speed_unit = "m/s" if self.units in ["metric", "standard"] else "mph"

        summary_parts = ["=== TRAVEL ITINERARY WEATHER ANALYSIS ===\n"]

        for i, result in enumerate(weather_results, 1):
            date = result.get('date')
            location = result.get('location')

            summary_parts.append(f"\n{'='*60}")
            summary_parts.append(f"ENTRY {i}: {date} - {location}")
            summary_parts.append(f"{'='*60}")

            # Handle errors
            if 'error' in result:
                summary_parts.append(f"❌ {result['error']}")
                summary_parts.append("")
                continue

            weather_data = result['weather_data']
            coords = result['coordinates']
            summary_parts.append(f"Coordinates: {coords[0]}, {coords[1]}")
            summary_parts.append(f"Timezone: {weather_data.get('timezone', 'UTC')}")
            summary_parts.append("")

            # Current weather
            if 'current' in weather_data:
                current = weather_data['current']
                dt = datetime.fromtimestamp(current['dt'])

                summary_parts.append("CURRENT WEATHER:")
                summary_parts.append(f"  Time: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
                summary_parts.append(f"  Temperature: {current.get('temp', 'N/A')}{temp_unit}")
                summary_parts.append(f"  Feels Like: {current.get('feels_like', 'N/A')}{temp_unit}")
                summary_parts.append(f"  Condition: {current.get('weather', [{}])[0].get('description', 'N/A').capitalize()}")
                summary_parts.append(f"  Humidity: {current.get('humidity', 'N/A')}%")
                summary_parts.append(f"  Wind Speed: {current.get('wind_speed', 'N/A')} {speed_unit}")
                summary_parts.append(f"  UV Index: {current.get('uvi', 'N/A')}")

                if 'rain' in current:
                    summary_parts.append(f"  Rain (1h): {current['rain'].get('1h', 0)} mm")
                if 'snow' in current:
                    summary_parts.append(f"  Snow (1h): {current['snow'].get('1h', 0)} mm")

                summary_parts.append("")

            # 7-day forecast (relevant for planning)
            if 'daily' in weather_data:
                summary_parts.append("7-DAY FORECAST:")
                for day in weather_data['daily'][:7]:
                    dt = datetime.fromtimestamp(day['dt'])
                    temp_min = day.get('temp', {}).get('min', 'N/A')
                    temp_max = day.get('temp', {}).get('max', 'N/A')
                    condition = day.get('weather', [{}])[0].get('description', 'N/A')
                    pop = day.get('pop', 0) * 100

                    summary_parts.append(
                        f"  {dt.strftime('%a %m/%d')}: {temp_min}-{temp_max}{temp_unit}, "
                        f"{condition}, Rain: {pop:.0f}%"
                    )
                summary_parts.append("")

            # Weather alerts
            if 'alerts' in weather_data and weather_data['alerts']:
                summary_parts.append("WEATHER ALERTS:")
                for alert in weather_data['alerts']:
                    summary_parts.append(f"  ⚠️  {alert.get('event', 'Alert')}")
                    start = datetime.fromtimestamp(alert.get('start', 0))
                    end = datetime.fromtimestamp(alert.get('end', 0))
                    summary_parts.append(f"  Valid: {start.strftime('%m/%d %H:%M')} - {end.strftime('%m/%d %H:%M')}")
                summary_parts.append("")

            # Travel advisory (if available)
            if 'travel_advisory' in result and result['travel_advisory']:
                advisory_data = result['travel_advisory']
                summary_parts.append("TRAVEL ADVISORY:")
                advisory_summary = self.travel_advisory.format_advisory_summary(advisory_data)
                # Indent the advisory summary
                for line in advisory_summary.split('\n'):
                    summary_parts.append(f"  {line}")
                summary_parts.append("")

        return "\n".join(summary_parts)

    def _get_itinerary_llm_analysis(self, itinerary_summary: str, has_travel_advisory: bool = False) -> str:
        """Use LLM to analyze itinerary weather data (single call for all locations).

        Args:
            itinerary_summary: Combined weather summary for all locations
            has_travel_advisory: Whether travel advisory data is included

        Returns:
            AI-generated analysis for the entire itinerary
        """
        system_prompt = """You are a helpful travel weather and safety analyst. Your job is to analyze weather data and travel advisories for multiple travel destinations and provide clear, actionable advice for trip planning.

Based on the itinerary data provided, you should:

1. **Summary by Location**: For each destination, provide:
   - Date and location
   - Temperature overview for the travel date
   - Key weather conditions to expect
   - Travel safety level and key warnings (if travel advisory provided)
   - Brief recommendations specific to that location

2. **Overall Trip Assessment**: Identify:
   - Best weather conditions across the itinerary
   - Challenging weather periods to be aware of
   - Any severe weather alerts
   - Travel safety considerations across destinations (if advisories provided)
   - Any high-risk destinations requiring extra caution

3. **Packing & Preparation**: Provide practical advice:
   - What to pack (considering all destinations and both weather and safety)
   - Special items needed for specific locations
   - Travel considerations (delays, outdoor activities, safety precautions)
   - Health and safety precautions (weather-related and travel advisory-related)
   - Entry requirements (if mentioned in advisories)

Be concise but thorough. Focus on actionable insights that help people plan their multi-location trip safely and comfortably."""

        if has_travel_advisory:
            format_section = """
## 📍 Weather by Destination

[For each location, provide date, location, temperature, conditions, travel advisory level/warnings if provided, and specific recommendations]

## 🌤️ Overall Trip Weather Assessment

[Summary of weather patterns across the trip, best/worst conditions, alerts]

## 🌍 Travel Safety Overview

[Summary of travel advisory levels across destinations, any high-risk locations, key safety considerations]

## 🎒 Packing & Travel Recommendations

[Consolidated packing list and travel advice for the entire itinerary, including both weather and safety considerations]

Remember to reference specific dates and locations in your analysis."""
        else:
            format_section = """
## 📍 Weather by Destination

[For each location, provide date, location, temperature, conditions, and specific recommendations]

## 🌤️ Overall Trip Weather Assessment

[Summary of weather patterns across the trip, best/worst conditions, alerts]

## 🎒 Packing & Travel Recommendations

[Consolidated packing list and travel advice for the entire itinerary]

Remember to reference specific dates and locations in your analysis."""

        user_prompt = f"""Please analyze the following travel itinerary data and provide a comprehensive report:

{itinerary_summary}

Provide your analysis in the following format:{format_section}
"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]

        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"Error getting LLM analysis: {e}")
            return f"Error analyzing itinerary weather: {e}\n\nRaw weather data:\n{itinerary_summary}"
