# Geocoding Feature - Location Name to Coordinates

## Overview

The weather agent now supports **automatic geocoding** using OpenStreetMap's Nominatim API. This means you can use **city names** instead of coordinates!

## How It Works

```
User Input: "Tokyo, Japan"
    ↓
OpenStreetMap Geocoding API
    ↓
Coordinates: (35.6769, 139.7639)
    ↓
OpenWeather API (1 call)
    ↓
AI Analysis with Google Gemini
    ↓
Weather Report with Recommendations
```

## Features

### ✅ Location Name Input
- Just type the city name - no need to look up coordinates!
- Examples: "Tokyo", "Paris, France", "New York, NY"

### ✅ Global Support
- Works for cities worldwide
- Supports multiple languages
- Automatic location detection

### ✅ Smart Geocoding
- Uses OpenStreetMap (free, open-source)
- Automatic retry logic for reliability
- Returns full location names for clarity

## Usage Examples

### Basic Usage
```bash
# Just use the city name
python main.py --location "Tokyo, Japan"

# Or just the city
python main.py --location "Paris"

# With specific region
python main.py --location "London, UK"
```

### With Other Options
```bash
# Imperial units
python main.py --location "Miami, FL" --units imperial

# Different AI model
python main.py --location "Sydney" --llm openai

# Specific model
python main.py --location "Mumbai, India" --model models/gemini-2.5-pro
```

### Old Method Still Works
```bash
# You can still use coordinates directly
python main.py --lat 35.6762 --lon 139.6503
```

## API Calls Overview

For each weather analysis with location name:

| Step | API | Purpose | Cost |
|------|-----|---------|------|
| 1 | OpenStreetMap Nominatim | Convert location to coordinates | FREE |
| 2 | OpenWeather One Call 3.0 | Get weather data | ~$0.001 |
| 3 | Google Gemini 2.5 Flash | AI analysis | ~$0.01 |

**Total cost per analysis**: < $0.02

## Test Results

### Geocoding Test - 8 Major Cities

| Location | Status | Coordinates | Full Name |
|----------|--------|-------------|-----------|
| San Francisco, CA | ✅ | (37.7879, -122.4075) | San Francisco, California, United States |
| New York | ✅ | (40.7127, -74.0060) | City of New York, New York, United States |
| Tokyo, Japan | ✅ | (35.6769, 139.7639) | 東京都, 日本 |
| Paris, France | ✅ | (48.8589, 2.3200) | Paris, Île-de-France, France |
| London | ✅ | (51.5074, -0.1278) | Greater London, England, United Kingdom |
| Sydney, Australia | ✅ | (-33.8698, 151.2083) | Sydney, New South Wales, Australia |
| Mumbai, India | ✅ | (19.0550, 72.8692) | Mumbai, Maharashtra, India |
| Cairo, Egypt | ✅ | (30.0444, 31.2357) | القاهرة, مصر |

**Success Rate**: 100%

### Real-World Tests

#### Test 1: Tokyo, Japan ✅
```bash
python main.py --location "Tokyo, Japan"
```
- Geocoded to: (35.6769, 139.7639)
- Weather data retrieved successfully
- AI analysis included:
  - Temperature summary (11.58°C)
  - Dryness advisory alert detected
  - Cold weather precautions
  - Weekly outlook with rain forecast

#### Test 2: Paris ✅
```bash
python main.py --location "Paris"
```
- Geocoded to: (48.8589, 2.3200)
- Weather data retrieved successfully
- AI analysis included:
  - Extreme cold warning (-3.95°C)
  - Snow-ice and low-temperature alerts
  - Detailed safety precautions
  - Weekly snow and rain forecast

## Technical Implementation

### New Files
- **src/geocoding.py** - Geocoding service using OpenStreetMap
- **test_geocoding.py** - Comprehensive geocoding tests

### Modified Files
- **src/weather_agent.py** - Added `analyze_weather_by_location()` method
- **main.py** - Updated to support location name input

### Dependencies
No new dependencies required! Uses existing `requests` package.

## Error Handling

If a location cannot be found:
```
❌ Error: Could not find coordinates for location 'Atlantis'.
Please check the spelling or try a different format
(e.g., 'City, State' or 'City, Country').
```

## OpenStreetMap Usage Policy

The agent follows OpenStreetMap's Nominatim usage policy:
- ✅ Includes proper User-Agent header
- ✅ Implements retry logic with delays
- ✅ Respects rate limits
- ✅ Free for educational/personal use

## Benefits

### For Users
- 🎯 **Easier to use** - No need to look up coordinates
- 🌍 **Global support** - Works for any location worldwide
- 📍 **Accurate** - OpenStreetMap has comprehensive global coverage
- 💰 **Free** - No additional API costs

### For Developers
- 🔧 **Simple integration** - Clean API with retry logic
- 📝 **Well-documented** - Clear docstrings and examples
- 🧪 **Tested** - 100% success rate on test suite
- 🔄 **Backward compatible** - Old coordinate method still works

## Future Enhancements

Potential improvements:
- [ ] Cache geocoding results to reduce API calls
- [ ] Support for landmarks (e.g., "Eiffel Tower")
- [ ] Multi-language location names
- [ ] Coordinate validation and suggestions

## Conclusion

The geocoding feature makes the weather agent **significantly more user-friendly** by allowing natural language location input. No more looking up coordinates - just type the city name and get your weather analysis!

---

**Test the feature**:
```bash
python test_geocoding.py          # Test geocoding service
python main.py --location "Tokyo"  # Get weather for Tokyo
```
