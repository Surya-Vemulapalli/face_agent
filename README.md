# Weather Agent

An AI-powered weather analysis agent that provides intelligent weather forecasts and travel recommendations using OpenWeather One Call API 3.0, OpenStreetMap geocoding, and LLM analysis.

## Features

### Core Weather Features
- **Current Weather**: Get real-time weather conditions
- **Hourly Forecast**: Up to 48-hour forecasts
- **Daily Forecast**: Up to 8-day forecasts
- **Weather Alerts**: National weather warnings and alerts
- **Flexible Units**: Support for metric (°C), imperial (°F), or standard (K) units

### AI-Powered Analysis
- **LLM Integration**: Google Gemini, Anthropic Claude, or OpenAI GPT
- **Intelligent Recommendations**: AI-generated clothing, travel, and safety advice
- **Context-Aware**: Analyzes patterns and provides actionable insights
- **Comprehensive Reports**: Combined weather and travel advisory analysis

### Travel Advisory Integration ⭐ NEW
- **Safety Information**: Get travel advisories for 225+ countries via TuGo API
- **Advisory Levels**: See safety warnings and travel risk levels
- **Entry Requirements**: Visa, passport, and documentation information
- **Health Recommendations**: Vaccination requirements and health advisories
- **Rate Limited**: Automatic 0.5s delays between API calls
- **Optional Feature**: Works with or without TuGo API key

### Multi-Location Support
- **Travel Itineraries**: Analyze weather for multiple destinations with dates
- **Rate Limiting**: Automatic 1.5s delays for geocoding, 1.25s for weather, 0.5s for advisories
- **Single LLM Call**: Optimized to analyze all locations in one request (cost-effective)
- **Comprehensive Output**: Date, location, weather details, travel advisories, and consolidated recommendations

### Location Features
- **Geocoding**: Convert location names to coordinates using OpenStreetMap
- **Multiple Formats**: City names, coordinates, or full addresses
- **Global Coverage**: Works for any location worldwide

### Reliability
- **Error Handling**: Built-in retry logic and comprehensive error handling
- **Graceful Degradation**: Continues processing even if some locations fail

## Installation

1. Clone this repository or navigate to the project directory

2. Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
```

Edit `.env` and add your API key:
```
OPENWEATHER_API_KEY=your_api_key_here
HOME_LATITUDE=37.7749
HOME_LONGITUDE=-122.4194
```

## Getting API Keys

### OpenWeather API Key (Required)
1. Go to [OpenWeather API](https://openweathermap.org/api)
2. Sign up for an account
3. Subscribe to the One Call API 3.0 (requires paid subscription)
4. Copy your API key to the `.env` file

**Note**: The One Call API 3.0 is not available on the free tier. You need a paid subscription (~$0.001 per call).

### LLM API Keys (Required for AI Analysis)

**Google Gemini** (Recommended - Cheapest):
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create an API key
3. Add to `.env`: `GOOGLE_API_KEY=your_key_here`

**Anthropic Claude** (Best Analysis):
1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Create an API key
3. Add to `.env`: `ANTHROPIC_API_KEY=your_key_here`

**OpenAI GPT** (Optional):
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create an API key
3. Add to `.env`: `OPENAI_API_KEY=your_key_here`

### TuGo Travel Advisory API Key (Optional - for Travel Advisories)

**TuGo Travel Advisory** (Free):
1. Go to [TuGo Developer Portal](https://developer.tugo.com/)
2. Sign up for a free account
3. Register an application to get your API key
4. Add to `.env`: `TUGO_API_KEY=your_key_here`

**Note**: Travel advisory is optional. The agent works without it but won't include safety/entry requirement information.

## Usage

### Single Location Analysis (AI-Powered)

```bash
# By location name (uses geocoding)
python main.py --location "Tokyo, Japan"

# By coordinates
python main.py --lat 35.6762 --lon 139.6503

# With specific LLM provider
python main.py --location "Paris" --llm anthropic

# With imperial units
python main.py --location "New York" --units imperial
```

### Multi-Location Itinerary ⭐ NEW

```bash
# Analyze weather for multiple dates and locations
python main.py --itinerary "2026-01-15:Tokyo,2026-01-20:Paris,2026-01-25:New York"

# With custom units and LLM
python main.py --itinerary "2026-01-10:London,2026-01-15:Rome" --units metric --llm google
```

**Itinerary Format**: `date1:location1,date2:location2,date3:location3`
- Date format: `YYYY-MM-DD`
- Location: City name, or "City, Country"
- Separator: Comma between entries, colon between date and location

### Test the Setup
```bash
# Test API connections and rate limiting
python tests/test_multi_location.py

# Test basic weather API
python tests/test_weather_api.py

# Test travel advisory API (optional - requires TUGO_API_KEY)
python tests/test_travel_advisory.py

# Test comprehensive edge cases
python tests/test_edge_cases.py
```

## Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--location` | Location name (e.g., "Tokyo, Japan") | None |
| `--itinerary` | Multiple date-location pairs (see format above) | None |
| `--lat` | Latitude for single location | From .env |
| `--lon` | Longitude for single location | From .env |
| `--units` | Unit system: `standard`, `metric`, `imperial` | `metric` |
| `--llm` | LLM provider: `google`, `anthropic`, `openai` | `google` |
| `--model` | Specific model name | Provider default |

## Example Output

### Single Location Analysis
```
================================================================================
🌤️  Weather Agent - AI-Powered Weather Analysis
================================================================================
Location: Tokyo, Japan
Units: metric
LLM: google
================================================================================

📍 Geocoding location: Tokyo, Japan...
🔍 Fetching weather data...
🤖 Analyzing with AI...

## 📊 Temperature Summary
Current temperature is 11.58°C (feels like 10.13°C). Over the next week,
temperatures will range from 2.9°C to 13.3°C, with the coldest point on
Thursday morning.

## ⚠️ Inclement Weather & Alerts
• Dryness Advisory active until Tuesday
• Light rain expected Friday (41% chance)
• Heavy rain Saturday (92% chance)

## 🛡️ Precautions & Recommendations

Clothing:
• Wear warm layers (coat, scarf, gloves)
• Bring umbrella for Friday-Saturday

Health:
• Stay hydrated due to dry conditions
• Use humidifier indoors

## 📅 Week Outlook
Cold and dry early week, rain arrives Friday. Weekend will be wet with
temperatures dropping. Clear and dry conditions return next week.

================================================================================
✅ Analysis complete!
================================================================================
```

### Multi-Location Itinerary
```
================================================================================
🌤️  Weather Agent - AI-Powered Weather Analysis
================================================================================
Mode: Multi-location itinerary (3 locations)
Units: metric
LLM: google
================================================================================

📍 Processing itinerary...
   Geocoding 3 locations (1.5s delay between each)...
   Fetching weather data (1.25s delay between each)...
🤖 Analyzing with AI...

## 📍 Weather by Destination

### 2026-01-15: Tokyo, Japan
Temperature: 8-12°C, Clear and cold
Recommendations: Warm jacket, comfortable for outdoor activities

### 2026-01-20: Paris, France
Temperature: 5-9°C, Overcast with possible drizzle
Recommendations: Waterproof jacket, umbrella essential

### 2026-01-25: New York, USA
Temperature: -2-4°C, Cold with possible snow
Recommendations: Heavy winter coat, boots, gloves

## 🌤️ Overall Trip Weather Assessment
Your trip spans winter conditions across three continents. Tokyo offers
the mildest weather, while New York will be the coldest with below-freezing
temperatures. Rain is likely in Paris.

## 🎒 Packing & Travel Recommendations

Essential Items:
• Layered clothing (temps range -2°C to 12°C)
• Waterproof jacket and umbrella
• Heavy winter coat for New York
• Warm accessories (gloves, scarf, hat)

Travel Considerations:
• Allow extra time in Paris for rain delays
• Monitor NYC weather for potential snow/flight delays

================================================================================
✅ Analysis complete!
================================================================================
```

## Configuration

You can customize default settings in `config.yaml`:

```yaml
# Default location
location:
  latitude: 37.7749
  longitude: -122.4194

# Default settings
defaults:
  units: "metric"
  language: "en"

# Forecast settings
forecast:
  default_days: 3
  default_hours: 12
```

## Project Structure

```
.
├── main.py                       # Entry point
├── config.yaml                   # Configuration file
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
├── README.md                     # This file
├── MULTI_LOCATION_USAGE.md       # Detailed multi-location guide
├── IMPLEMENTATION_SUMMARY.md     # Technical implementation details
├── AGENT_WORKFLOW.md             # Agent workflow documentation
├── TRAVEL_ADVISORY_INTEGRATION.md # Travel advisory feature documentation
├── LINKEDIN_POST.md              # LinkedIn post about the project
├── src/
│   ├── __init__.py
│   ├── weather_client.py         # OpenWeather API client (with rate limiting)
│   ├── weather_agent.py          # LLM-powered weather agent
│   ├── geocoding.py              # OpenStreetMap geocoding (with rate limiting)
│   └── travel_advisory.py        # TuGo Travel Advisory API client (with rate limiting)
└── tests/
    ├── test_weather_api.py       # Weather API test
    ├── test_multi_location.py    # Multi-location test suite
    ├── test_travel_advisory.py   # Travel advisory API test
    ├── test_edge_cases.py        # Comprehensive edge case tests
    ├── test_geocoding.py         # Geocoding service tests
    └── test_setup.py             # Initial setup validation
```

## Documentation

- **[README.md](README.md)** - This file, main documentation
- **[MULTI_LOCATION_USAGE.md](MULTI_LOCATION_USAGE.md)** - Comprehensive multi-location guide
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Technical implementation details
- **[AGENT_WORKFLOW.md](AGENT_WORKFLOW.md)** - Complete workflow and architecture

## Key Components

### Weather Client (`src/weather_client.py`)
- `get_weather()` - Get all weather data with custom excludes
- `get_current_weather()` - Get only current weather
- `get_forecast()` - Get hourly or daily forecast
- `get_weather_alerts()` - Get weather alerts only
- Rate limiting: 1.25s between API calls

### Geocoding Service (`src/geocoding.py`)
- `geocode()` - Convert location name to coordinates
- `geocode_batch()` - Batch geocoding with rate limiting
- `reverse_geocode()` - Convert coordinates to location name
- Rate limiting: 1.5s between API calls

### Travel Advisory Client (`src/travel_advisory.py`)
- `get_advisory()` - Get travel advisory for a location
- `get_advisory_batch()` - Batch advisory retrieval with rate limiting
- `format_advisory_summary()` - Format advisory data for display
- Rate limiting: 0.5s between API calls
- Supports 225+ countries via TuGo API

### Weather Agent (`src/weather_agent.py`)
- `analyze_weather()` - Single location AI analysis
- `analyze_weather_by_location()` - Single location by name (with advisory)
- `analyze_weather_itinerary()` - Multi-location analysis (with advisories)
- Supports Google Gemini, Anthropic Claude, OpenAI GPT
- Integrates weather + travel advisory data for comprehensive analysis

## Troubleshooting

### API Key Issues

**"OpenWeather API key is required"**
- Ensure `OPENWEATHER_API_KEY` is set in your `.env` file
- Verify the API key is valid

**"Error fetching weather data: 401"**
- Your API key is invalid or has expired
- Get a new API key from OpenWeather

**"Error fetching weather data: 403"**
- You don't have access to the One Call API 3.0
- Subscribe to the One Call API 3.0 on the OpenWeather website

**LLM API key missing**
- Check that your LLM API key is set in `.env`
- Use `--llm google` for Google Gemini (or `anthropic`, `openai`)

### Location Issues

**"Could not geocode location"**
- Check spelling of location name
- Try adding country/state: "Paris, France" instead of "Paris"
- Use major city names for better results

**"Error fetching weather data: 400"**
- Check that your coordinates are valid (-90 to 90 for lat, -180 to 180 for lon)

### Rate Limiting

The client includes automatic rate limiting:
- **Geocoding**: 1.5s delay between calls
- **Weather API**: 1.25s delay between calls
- No manual intervention needed

If you see rate limit errors despite built-in delays, wait a few minutes and try again.

### Itinerary Format

**"Error parsing itinerary"**
- Use format: `date1:location1,date2:location2`
- Date format: `YYYY-MM-DD`
- Example: `2024-01-15:Tokyo,2024-01-20:Paris`

## Performance

### Single Location
- Time: ~5-7 seconds
- Cost: ~$0.011 per analysis
- API calls: 1 geocoding (if needed) + 1 weather + 1 LLM

### Multi-Location (3 locations)
- Time: ~10-12 seconds
- Cost: ~$0.013 total (~$0.004 per location)
- API calls: 3 geocoding + 3 weather + **1 LLM** (optimized!)

**Multi-location is more cost-effective per location due to single LLM call optimization.**

## OpenWeather API Documentation

- [One Call API 3.0 Documentation](https://openweathermap.org/api/one-call-3)
- [API Response Fields](https://openweathermap.org/api/one-call-3#current)
- [Pricing](https://openweathermap.org/price)

## License

MIT License - feel free to use and modify for your needs.

## Disclaimer

This tool uses the OpenWeather API. Ensure you comply with OpenWeather's Terms of Service and API usage policies. API costs and rate limits apply based on your subscription plan.
