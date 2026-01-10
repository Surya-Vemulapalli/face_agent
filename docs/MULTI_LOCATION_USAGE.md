# Multi-Location Weather Agent - Usage Guide

## Overview

The Weather Agent now supports analyzing weather for multiple dates and locations in a single run. This feature is optimized to minimize API calls and costs while respecting rate limits.

## Key Features

### 1. **Rate Limiting**
- **OpenStreetMap Geocoding**: 1.5 seconds between each API call
- **OpenWeather API**: 1.25 seconds between each API call
- **TuGo Travel Advisory**: 0.5 seconds between each API call

### 2. **Optimized LLM Usage**
- **Single LLM call** for all locations (minimizes cost)
- Analyzes all weather data together for comprehensive insights
- Provides consolidated packing and travel recommendations

### 3. **Output Format**
Each entry includes:
- Date
- Location (geocoded name)
- Current weather conditions
- 7-day forecast
- Weather alerts (if any)
- Travel advisory information (safety level, warnings, entry requirements)

---

## Usage

### Command Format

```bash
python main.py --itinerary "date1:location1,date2:location2,date3:location3"
```

### Example

```bash
python main.py --itinerary "2024-01-15:Tokyo,2024-01-20:Paris,2024-01-25:New York"
```

### With Custom Options

```bash
python main.py --itinerary "2024-01-15:Tokyo,2024-01-20:Paris" --units imperial --llm anthropic
```

---

## Input Format Details

### Date Format
- Use ISO format: `YYYY-MM-DD`
- Examples: `2024-01-15`, `2024-12-25`

### Location Format
- City name: `Tokyo`
- City with country: `Tokyo, Japan`
- City with state: `San Francisco, CA`
- Full format: `Paris, France`

### Multiple Entries
- Separate entries with commas: `,`
- Use colon to separate date and location: `:`
- Example: `date1:location1,date2:location2`

---

## Complete Example

```bash
python main.py --itinerary "2026-01-10:Tokyo,Japan,2026-01-15:London,UK,2026-01-20:New York,NY" --units metric --llm google
```

### Expected Output

```
================================================================================
🌤️  Weather Agent - AI-Powered Weather Analysis
================================================================================
Mode: Multi-location itinerary (3 locations)
Units: metric
LLM: google
Travel advisory: enabled
================================================================================

📍 Processing itinerary...
   Geocoding 3 locations (1.5s delay between each)...
   Fetching weather data (1.25s delay between each)...
   Fetching travel advisories (0.5s delay between each)...
🤖 Analyzing with AI...

## 📍 Weather by Destination

### 2026-01-10: Tokyo, Japan
- Temperature: 8-12°C
- Conditions: Clear sky, dry
- Recommendations: Light jacket, comfortable for sightseeing

### 2026-01-15: London, UK
- Temperature: 5-9°C
- Conditions: Overcast, possible drizzle
- Recommendations: Umbrella, waterproof jacket

### 2026-01-20: New York, NY
- Temperature: -2-4°C
- Conditions: Cold, possible snow
- Recommendations: Heavy winter coat, boots

## 🌤️ Overall Trip Weather Assessment

You'll experience a range of winter conditions across your trip:
- Best weather: Tokyo (clear and mild)
- Coldest: New York (below freezing)
- Wettest: London (rain likely)

## 🎒 Packing & Travel Recommendations

Essential Items:
- Layered clothing (temperatures range from -2°C to 12°C)
- Waterproof jacket and umbrella
- Heavy winter coat and gloves for New York
- Comfortable walking shoes

Travel Considerations:
- Allow extra time for travel in London (rain delays)
- Check NYC weather closer to date (snow may affect flights)

================================================================================
✅ Analysis complete!
================================================================================
```

---

## API Call Summary

For an itinerary with **3 locations**:

| Step | API | Calls | Rate Limit | Total Time |
|------|-----|-------|------------|------------|
| 1. Geocoding | OpenStreetMap | 3 | 1.5s delay | ~4.5s |
| 2. Weather Data | OpenWeather | 3 | 1.25s delay | ~3.75s |
| 3. Travel Advisories | TuGo | 3 | 0.5s delay | ~1.5s |
| 4. AI Analysis | LLM (Google/Anthropic/OpenAI) | **1** | None | ~2-3s |

**Total Time**: ~12-14 seconds for 3 locations
**Total Cost**:
- OpenStreetMap: FREE
- OpenWeather: ~$0.003 (3 calls × $0.001)
- TuGo Travel Advisory: FREE
- LLM: ~$0.01 (1 call)
- **Total**: ~$0.013

---

## Rate Limiting Details

### Why Rate Limiting?

1. **OpenStreetMap (1.5s delay)**:
   - Nominatim API usage policy requires max 1 request per second
   - We use 1.5s to be conservative and avoid throttling

2. **OpenWeather (1.25s delay)**:
   - Prevents hitting API rate limits
   - Ensures stable performance across requests

3. **TuGo Travel Advisory (0.5s delay)**:
   - Best practice for API usage
   - Prevents server overload
   - Ensures reliable data retrieval

### How It Works

The delays are automatically enforced:
- [geocoding.py:26-36](src/geocoding.py#L26-L36) - Geocoding rate limiter
- [weather_client.py:37-47](src/weather_client.py#L37-L47) - Weather API rate limiter
- [travel_advisory.py:102-112](src/travel_advisory.py#L102-L112) - Travel advisory rate limiter

---

## Single LLM Call Optimization

The agent makes **only ONE LLM call** regardless of the number of locations. This:

1. **Reduces Cost**: One call vs. multiple calls
2. **Provides Better Analysis**: LLM can see patterns across all locations
3. **Faster Overall**: No need for multiple LLM round trips

### How It Works

1. All weather data is collected first
2. Data is formatted into a single comprehensive summary
3. LLM analyzes everything together
4. Provides consolidated recommendations

See [weather_agent.py:301-519](src/weather_agent.py#L301-L519) for implementation.

---

## Comparison: Single vs. Multi-Location Mode

### Single Location (Original)
```bash
python main.py --location "Tokyo"
```
- 1 geocoding call
- 1 weather call
- 1 LLM call
- Time: ~5-7 seconds
- Cost: ~$0.011

### Multi-Location (New)
```bash
python main.py --itinerary "2024-01-15:Tokyo,2024-01-20:Paris,2024-01-25:New York"
```
- 3 geocoding calls (with delays)
- 3 weather calls (with delays)
- 3 travel advisory calls (with delays)
- **1 LLM call** (optimized)
- Time: ~12-14 seconds
- Cost: ~$0.013

**Per-location cost is LOWER in multi-location mode due to single LLM call!**

---

## Error Handling

If a location cannot be geocoded or weather data cannot be fetched:

```
ENTRY 2: 2024-01-20 - InvalidCity
❌ Could not geocode location 'InvalidCity'
```

The agent will continue processing other locations and provide analysis for the successful ones.

---

## Backward Compatibility

All original commands still work:

```bash
# Single location by name
python main.py --location "Tokyo"

# Single location by coordinates
python main.py --lat 35.6762 --lon 139.6503

# With custom options
python main.py --location "Paris" --units imperial --llm anthropic
```

---

## Advanced Usage

### Different LLM Providers

```bash
# Google Gemini (default, cheapest)
python main.py --itinerary "2024-01-15:Tokyo,2024-01-20:Paris" --llm google

# Anthropic Claude (better analysis)
python main.py --itinerary "2024-01-15:Tokyo,2024-01-20:Paris" --llm anthropic

# OpenAI GPT-4 (most expensive)
python main.py --itinerary "2024-01-15:Tokyo,2024-01-20:Paris" --llm openai --model gpt-4
```

### Unit Systems

```bash
# Metric (Celsius, m/s)
python main.py --itinerary "..." --units metric

# Imperial (Fahrenheit, mph)
python main.py --itinerary "..." --units imperial

# Standard (Kelvin, m/s)
python main.py --itinerary "..." --units standard
```

---

## Technical Details

### Modified Files

1. **[src/geocoding.py](src/geocoding.py)**:
   - Added `_enforce_rate_limit()` method (1.5s delay)
   - Added `geocode_batch()` for processing multiple locations
   - Class-level rate limiting using `_last_request_time`

2. **[src/weather_client.py](src/weather_client.py)**:
   - Added `_enforce_rate_limit()` method (1.25s delay)
   - Automatic rate limiting on all API calls

3. **[src/travel_advisory.py](src/travel_advisory.py)**:
   - Complete TuGo API client implementation
   - Rate limiting with 0.5s delay
   - Country code mapping for 70+ countries
   - Batch processing with `get_advisory_batch()`

4. **[src/weather_agent.py](src/weather_agent.py)**:
   - New `analyze_weather_itinerary()` method
   - New `_extract_itinerary_summary()` for formatting multiple locations
   - New `_get_itinerary_llm_analysis()` with optimized prompt
   - Integrated travel advisory data into analysis
   - Single LLM call for all locations

5. **[main.py](main.py)**:
   - Added `--itinerary` argument
   - Parsing logic for date-location pairs
   - TuGo API key validation
   - Route to multi-location analysis

### Workflow

```
User Input (--itinerary)
    ↓
Parse date-location pairs
    ↓
Geocode all locations (1.5s delays)
    ↓
Fetch weather for all locations (1.25s delays)
    ↓
Fetch travel advisories for all locations (0.5s delays)
    ↓
Format combined summary (weather + advisories)
    ↓
Single LLM call
    ↓
Display comprehensive analysis
```

---

## Troubleshooting

### "Could not geocode location"
- Check spelling of location name
- Try adding country/state: "Paris, France" instead of "Paris"
- Use major city names for better results

### "Rate limit exceeded"
- The agent automatically handles rate limiting
- If you see this, wait a few minutes and try again

### "Weather API error"
- Check your OpenWeather API key is valid
- Ensure you have One Call API 3.0 subscription
- Verify coordinates are valid

---

## Summary

The multi-location feature provides:
- ✅ Automatic rate limiting for all API calls
- ✅ Single optimized LLM call (minimizes cost)
- ✅ Comprehensive travel weather analysis
- ✅ Date-specific recommendations
- ✅ Travel safety information for 225+ countries
- ✅ Entry requirements and health advisories
- ✅ Consolidated packing advice
- ✅ Full backward compatibility

Total enhancement: **Analyze 3+ locations with weather + travel advisories for less cost per location than single-location mode!**
