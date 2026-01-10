# Weather Agent - End-to-End Workflow

## Overview

The Weather Agent is an AI-powered system that takes location input(s), fetches comprehensive weather data, retrieves travel safety information, and provides intelligent analysis with personalized recommendations.

**Modes**:
- **Single Location**: Analyze weather for one location with detailed recommendations and travel advisory
- **Multi-Location Itinerary** ⭐ NEW: Analyze weather for multiple date-location pairs with consolidated travel advice and safety information

---

## Complete Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INPUT                                   │
│                                                                   │
│   python main.py --location "Tokyo, Japan"                      │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  STEP 1: INPUT VALIDATION                        │
│                     (main.py)                                    │
│                                                                   │
│  • Load environment variables (.env)                             │
│  • Validate API keys (OpenWeather, Google/Anthropic/OpenAI)     │
│  • Parse command-line arguments                                  │
│  • Initialize WeatherAgent                                       │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 2: GEOCODING (Optional)                        │
│           (src/geocoding.py - GeocodingService)                 │
│                                                                   │
│  IF location name provided:                                      │
│    ┌──────────────────────────────────────────────┐            │
│    │ OpenStreetMap Nominatim API Call             │            │
│    │ Input: "Tokyo, Japan"                         │            │
│    │ Output: (35.6769, 139.7639)                   │            │
│    │         "東京都, 日本"                         │            │
│    │ Cost: FREE                                     │            │
│    │ Time: ~1-2 seconds                            │            │
│    └──────────────────────────────────────────────┘            │
│                                                                   │
│  ELSE use coordinates from --lat/--lon or .env                   │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│          STEP 3: TRAVEL ADVISORY RETRIEVAL (Optional)            │
│       (src/travel_advisory.py - TravelAdvisoryClient)           │
│                                                                   │
│  IF TuGo API key available:                                      │
│    ┌──────────────────────────────────────────────┐            │
│    │ TuGo Travel Advisory API Call                │            │
│    │ Input: "Japan" (from "Tokyo, Japan")         │            │
│    │ Output: Advisory data (safety, entry, health)│            │
│    │ Cost: FREE                                     │            │
│    │ Time: ~1-2 seconds                            │            │
│    └──────────────────────────────────────────────┘            │
│                                                                   │
│  ELSE skip advisory (graceful degradation)                       │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│            STEP 4: WEATHER DATA RETRIEVAL                        │
│         (src/weather_client.py - OpenWeatherClient)             │
│                                                                   │
│  ⚡ SINGLE API CALL to OpenWeather One Call API 3.0             │
│                                                                   │
│  Request:                                                         │
│    https://api.openweathermap.org/data/3.0/onecall              │
│    ?lat=35.6769&lon=139.7639                                    │
│    &exclude=minutely                                             │
│    &units=metric                                                 │
│    &appid=YOUR_API_KEY                                           │
│                                                                   │
│  Response Contains:                                               │
│    ┌─────────────────────────────────┐                          │
│    │ • Current Weather               │                          │
│    │   - Temperature, feels like     │                          │
│    │   - Humidity, pressure           │                          │
│    │   - Wind speed, direction        │                          │
│    │   - UV index, visibility         │                          │
│    │   - Cloud coverage               │                          │
│    │   - Weather condition            │                          │
│    │                                  │                          │
│    │ • Hourly Forecast (48 hours)    │                          │
│    │   - Temperature per hour         │                          │
│    │   - Precipitation probability    │                          │
│    │   - Weather conditions           │                          │
│    │                                  │                          │
│    │ • Daily Forecast (8 days)       │                          │
│    │   - Min/max temperatures         │                          │
│    │   - Weather summary              │                          │
│    │   - Precipitation probability    │                          │
│    │                                  │                          │
│    │ • Weather Alerts                 │                          │
│    │   - Active warnings              │                          │
│    │   - Advisory messages            │                          │
│    │   - Valid time periods           │                          │
│    └─────────────────────────────────┘                          │
│                                                                   │
│  Cost: ~$0.001 per call                                          │
│  Time: ~1-2 seconds                                              │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│            STEP 5: DATA EXTRACTION & FORMATTING                  │
│       (src/weather_agent.py - _extract_weather_summary)         │
│                                                                   │
│  Process raw weather data into structured summary:               │
│                                                                   │
│  ┌────────────────────────────────────────────────────┐         │
│  │ === CURRENT WEATHER ===                            │         │
│  │ Time: 2026-01-04 23:00:00                          │         │
│  │ Temperature: 11.58°C (Feels like: 10.13°C)         │         │
│  │ Condition: Clear sky                               │         │
│  │ Humidity: 65%, Wind: 3.5 m/s                       │         │
│  │                                                     │         │
│  │ === NEXT 12 HOURS ===                              │         │
│  │ 00:00: 11.2°C, Clear, Rain: 0%                     │         │
│  │ 01:00: 10.8°C, Clear, Rain: 0%                     │         │
│  │ ...                                                 │         │
│  │                                                     │         │
│  │ === 7-DAY FORECAST ===                             │         │
│  │ Sun 01/05: 6-12°C, Light rain, Rain: 41%           │         │
│  │ Mon 01/06: 7-13°C, Cloudy, Rain: 20%               │         │
│  │ ...                                                 │         │
│  │                                                     │         │
│  │ === WEATHER ALERTS ===                             │         │
│  │ ⚠️ Dryness Advisory                                │         │
│  │ Valid: 01/04 10:00 - 01/06 10:00                   │         │
│  │                                                     │         │
│  │ === TRAVEL ADVISORY ===                            │         │
│  │ **Japan**                                          │         │
│  │ Advisory Level: Exercise normal precautions        │         │
│  │ Last updated: 2026-01-04                           │         │
│  └────────────────────────────────────────────────────┘         │
│                                                                   │
│  Output: Formatted text summary ready for LLM (weather + advisory)│
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 6: AI ANALYSIS & RECOMMENDATIONS               │
│           (src/weather_agent.py - _get_llm_analysis)            │
│                                                                   │
│  LLM API Call (Google Gemini / Anthropic Claude / OpenAI GPT)   │
│                                                                   │
│  System Prompt:                                                  │
│  ┌──────────────────────────────────────────────────┐          │
│  │ "You are a weather and travel analyst. Analyze   │          │
│  │ the weather data and travel advisory and provide: │          │
│  │  1. Temperature Summary                           │          │
│  │  2. Inclement Weather & Alerts                    │          │
│  │  3. Travel Advisory (if available)                │          │
│  │  4. Precautions & Recommendations                 │          │
│  │  5. Week Outlook"                                 │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                   │
│  User Prompt:                                                    │
│  ┌──────────────────────────────────────────────────┐          │
│  │ "Analyze this weather data for Tokyo, Japan:     │          │
│  │  [Full weather summary from Step 5]              │          │
│  │  [Travel advisory data if available]"            │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                   │
│  LLM Processing:                                                 │
│    • Analyzes temperature patterns                               │
│    • Identifies severe weather                                   │
│    • Assesses risks and hazards                                  │
│    • Incorporates travel safety information                      │
│    • Considers entry requirements and health advisories          │
│    • Generates contextual recommendations                        │
│    • Creates weekly outlook                                      │
│                                                                   │
│  Cost: ~$0.01 per analysis (Gemini 2.5 Flash)                   │
│  Time: ~2-3 seconds                                              │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  STEP 7: FORMAT OUTPUT                           │
│              (src/weather_agent.py)                              │
│                                                                   │
│  LLM returns structured analysis:                                │
│                                                                   │
│  ┌────────────────────────────────────────────────┐            │
│  │ ## 📊 Temperature Summary                      │            │
│  │ Current: 11.58°C (feels like 10.13°C)          │            │
│  │ Week ahead: Highs 7-13°C, Lows 4-7°C           │            │
│  │ Coldest: Thursday morning at 2.9°C             │            │
│  │                                                 │            │
│  │ ## ⚠️ Inclement Weather & Alerts               │            │
│  │ • Dryness Advisory (Until Tue 01/06)           │            │
│  │ • Light rain expected Friday (41% chance)       │            │
│  │ • Heavy rain Saturday (92% chance)              │            │
│  │                                                 │            │
│  │ ## 🌍 Travel Advisory                          │            │
│  │ **Japan**                                       │            │
│  │ Advisory Level: Exercise normal precautions     │            │
│  │ Japan is generally very safe. Entry requires    │            │
│  │ valid passport. No specific vaccinations needed.│            │
│  │ *Last updated: 2026-01-04*                     │            │
│  │                                                 │            │
│  │ ## 🛡️ Precautions & Recommendations            │            │
│  │ Clothing:                                       │            │
│  │ • Wear warm layers (coat, hat, gloves)          │            │
│  │ • Bring umbrella for Fri-Sat                    │            │
│  │                                                 │            │
│  │ Health:                                         │            │
│  │ • Stay hydrated (dry conditions)                │            │
│  │ • Use humidifier indoors                        │            │
│  │                                                 │            │
│  │ Safety:                                         │            │
│  │ • Fire safety precautions (dryness)             │            │
│  │ • Drive carefully in rain (Fri-Sat)             │            │
│  │                                                 │            │
│  │ Travel:                                         │            │
│  │ • Ensure passport is valid                      │            │
│  │ • No special entry requirements                 │            │
│  │ • Country is very safe for travelers            │            │
│  │                                                 │            │
│  │ ## 📅 Week Outlook                             │            │
│  │ Cold and dry early week, rain arrives Friday    │            │
│  │ Weekend will be wet. Clear and dry next week.   │            │
│  └────────────────────────────────────────────────┘            │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 8: DISPLAY TO USER                        │
│                      (main.py)                                   │
│                                                                   │
│  Print formatted analysis to console                             │
│  User sees complete weather report with recommendations          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Detailed Step-by-Step Breakdown

### Step 1: Input Validation & Initialization

**File**: `main.py`

**What Happens**:
1. Parse command-line arguments (`--location`, `--units`, `--llm`, etc.)
2. Load environment variables from `.env` file
3. Validate required API keys exist
4. Initialize `WeatherAgent` with selected LLM provider

**Input**:
```bash
python main.py --location "Tokyo, Japan" --units metric --llm google
```

**Output**:
- Validated configuration
- Initialized agent instance

**Time**: < 1 second

---

### Step 2: Geocoding (If Location Name Provided)

**File**: `src/geocoding.py`

**What Happens**:
1. Send location name to OpenStreetMap Nominatim API
2. Receive coordinates and formatted location name
3. Cache result for this session

**API Call**:
```http
GET https://nominatim.openstreetmap.org/search
?q=Tokyo, Japan
&format=json
&limit=1
```

**Response**:
```json
{
  "lat": "35.6769",
  "lon": "139.7639",
  "display_name": "東京都, 日本"
}
```

**Features**:
- ✅ Automatic retry on failure (3 attempts)
- ✅ Exponential backoff
- ✅ Rate limiting (1 req/sec)
- ✅ Free (no API key needed)

**Time**: 1-2 seconds

---

### Step 3: Weather Data Retrieval

**File**: `src/weather_client.py`

**What Happens**:
1. **Single API call** to OpenWeather One Call API 3.0
2. Fetch ALL weather data at once (optimized for cost)
3. Exclude minutely data (not needed)

**API Call**:
```http
GET https://api.openweathermap.org/data/3.0/onecall
?lat=35.6769
&lon=139.7639
&exclude=minutely
&units=metric
&appid=YOUR_API_KEY
```

**Data Retrieved**:
- **Current**: Real-time conditions
- **Hourly**: Next 48 hours
- **Daily**: Next 8 days
- **Alerts**: Active weather warnings

**Optimization**:
- ⚡ Single API call (not multiple)
- 💰 Cost-effective (~$0.001 per call)
- 🎯 Only fetches needed data

**Time**: 1-2 seconds

---

### Step 4: Data Extraction & Formatting

**File**: `src/weather_agent.py` (method: `_extract_weather_summary`)

**What Happens**:
1. Parse raw JSON response from OpenWeather
2. Extract key information:
   - Current conditions
   - Next 12 hours hourly
   - Next 7 days daily
   - Weather alerts
3. Format into readable text summary

**Example Output**:
```
Location: Tokyo, Japan
Timezone: Asia/Tokyo

=== CURRENT WEATHER ===
Time: 2026-01-04 23:00:00
Temperature: 11.58°C
Feels Like: 10.13°C
Condition: Clear sky
Humidity: 65%
Wind Speed: 3.5 m/s

=== NEXT 12 HOURS ===
00:00: 11.2°C, Clear sky, Rain chance: 0%
01:00: 10.8°C, Clear sky, Rain chance: 0%
...
```

**Purpose**: Create structured input for LLM

**Time**: < 1 second

---

### Step 5: AI Analysis & Recommendations

**File**: `src/weather_agent.py` (method: `_get_llm_analysis`)

**What Happens**:
1. Send weather summary to LLM (Google Gemini / Anthropic / OpenAI)
2. LLM analyzes data intelligently
3. Generate structured recommendations

**LLM Prompt Structure**:

**System Prompt**:
```
You are a weather analyst. Analyze weather data and provide:
1. Temperature Summary - trends and significant changes
2. Inclement Weather & Alerts - severe conditions
3. Precautions & Recommendations - practical advice
4. Week Outlook - summary of upcoming weather
```

**User Prompt**:
```
Analyze this weather data for Tokyo, Japan:
[Full weather summary from Step 4]

Provide analysis in this format:
## 📊 Temperature Summary
## ⚠️ Inclement Weather & Alerts
## 🛡️ Precautions & Recommendations
## 📅 Week Outlook
```

**LLM Processing**:
- Identifies temperature patterns
- Detects severe weather
- Assesses risks
- Generates contextual advice
- Creates weekly summary

**Cost by Provider**:
- Google Gemini 2.5 Flash: ~$0.01
- Anthropic Claude Sonnet: ~$0.05
- OpenAI GPT-4: ~$0.10

**Time**: 2-3 seconds

---

### Step 6: Format Output

**File**: `src/weather_agent.py`

**What Happens**:
1. Receive LLM response
2. Validate structure
3. Return formatted analysis

**Example Output**:
```markdown
## 📊 Temperature Summary
Current: 11.58°C (feels like 10.13°C)
Week ahead: Highs 7-13°C, Lows 4-7°C
...

## ⚠️ Inclement Weather & Alerts
• Dryness Advisory until Tuesday
• Rain expected Friday-Saturday
...

## 🛡️ Precautions & Recommendations
Clothing: Warm layers, umbrella for weekend
Health: Stay hydrated, use humidifier
...

## 📅 Week Outlook
Cold and dry early week, rain arrives Friday...
```

---

### Step 7: Display to User

**File**: `main.py`

**What Happens**:
1. Print analysis to console
2. Show completion message

**Output**:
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

[Full weather analysis displayed]

================================================================================
✅ Analysis complete!
================================================================================
```

---

## API Call Summary

| Step | API | Purpose | Cost | Time |
|------|-----|---------|------|------|
| 2 | OpenStreetMap Nominatim | Geocoding | FREE | 1-2s |
| 3 | TuGo Travel Advisory | Travel safety info | FREE | 1-2s |
| 4 | OpenWeather One Call 3.0 | Weather data | ~$0.001 | 1-2s |
| 6 | Google Gemini / Claude / GPT | AI analysis | ~$0.01 | 2-3s |

**Total Time**: ~6-9 seconds (with travel advisory)
**Total Cost**: ~$0.011 per analysis

---

## Data Flow Diagram

```
User Input
    ↓
[main.py]
    ↓
Location Name → [GeocodingService] → Coordinates
    ↓
[WeatherAgent.analyze_weather_by_location()]
    ↓
Coordinates → [OpenWeatherClient] → Raw Weather Data
    ↓
Coordinates → [TravelAdvisoryClient] → Travel Advisory Data
    ↓
[WeatherAgent._extract_weather_summary()]
    ↓
Weather + Advisory Summary → [LLM via ChatOpenAI/ChatAnthropic/ChatGoogleGenerativeAI]
    ↓
AI Analysis
    ↓
[main.py prints to console]
    ↓
User sees recommendations
```

---

## Error Handling Flow

```
User Input
    ↓
[Validate API Keys] → Missing? → Show error, exit
    ↓ Valid
[Geocode Location] → Failed? → Show error, exit
    ↓ Success
[Fetch Travel Advisory] → Failed? → Log warning, continue
    ↓ Success or Skip
[Fetch Weather] → Failed? → Retry 3x → Still failed? → Show raw data
    ↓ Success
[LLM Analysis] → Failed? → Show raw weather summary
    ↓ Success
Display Analysis
```

---

## Key Design Principles

### 1. **Cost Optimization**
- ⚡ Single API call to OpenWeather
- 🆓 Free geocoding via OpenStreetMap
- 💰 Uses affordable LLM (Gemini 2.5 Flash default)

### 2. **Reliability**
- 🔄 Automatic retries with exponential backoff
- 🛡️ Graceful error handling
- 📊 Fallback to raw data if LLM fails

### 3. **User Experience**
- 🎯 Simple input (just type city name)
- ⚡ Fast response (5-7 seconds)
- 📱 Clear, actionable recommendations

### 4. **Flexibility**
- 🌍 Works globally
- 🎛️ Multiple LLM providers
- 📏 Metric/Imperial units
- 🔧 Extensible architecture

---

## Example: Complete Trace

**Command**:
```bash
python main.py --location "Tokyo, Japan" --units metric
```

**Execution Trace**:
```
[0.0s] START - Load .env, validate API keys
[0.1s] Initialize WeatherAgent with Google Gemini
[0.2s] Geocode "Tokyo, Japan" via OpenStreetMap
[1.5s] Received coordinates: (35.6769, 139.7639)
[1.6s] Fetch travel advisory from TuGo API
[2.8s] Received advisory data (Japan - Level 0)
[2.9s] Fetch weather from OpenWeather API
[4.3s] Received weather data (current, hourly, daily, alerts)
[4.4s] Extract and format weather + advisory summary
[4.5s] Send to Google Gemini for analysis
[7.0s] Received AI analysis
[7.1s] Display formatted analysis to user
[7.2s] COMPLETE
```

**Total Time**: ~7.2 seconds
**API Calls**: 4 (OpenStreetMap, TuGo, OpenWeather, Gemini)
**Total Cost**: ~$0.011

---

## File Structure & Responsibilities

```
main.py
├── Parse arguments
├── Validate environment
├── Initialize WeatherAgent
└── Display results

src/
├── weather_agent.py (WeatherAgent)
│   ├── analyze_weather_by_location()  [Orchestrates workflow]
│   ├── analyze_weather()               [Core analysis]
│   ├── _extract_weather_summary()      [Data formatting]
│   └── _get_llm_analysis()             [AI integration]
│
├── weather_client.py (OpenWeatherClient)
│   ├── get_weather()                   [Fetch all weather data]
│   ├── get_current_weather()           [Current only]
│   ├── get_forecast()                  [Hourly/daily only]
│   └── _make_request()                 [HTTP with retry]
│
├── travel_advisory.py (TravelAdvisoryClient)
│   ├── get_advisory()                  [Get advisory for location]
│   ├── get_advisory_batch()            [Batch with rate limiting]
│   ├── format_advisory_summary()       [Format for display]
│   └── _enforce_rate_limit()           [0.5s delay enforcer]
│
└── geocoding.py (GeocodingService)
    ├── geocode()                       [Name → Coordinates]
    ├── reverse_geocode()               [Coordinates → Name]
    └── get_location_details()          [Detailed info]
```

---

## Summary

The Weather Agent workflow is designed to be:

1. **Simple for users**: Just type a city name
2. **Cost-effective**: Single weather API call, free geocoding
3. **Intelligent**: AI-powered analysis with context-aware recommendations
4. **Reliable**: Automatic retries, graceful error handling
5. **Fast**: Complete analysis in 5-7 seconds
6. **Global**: Works for any location worldwide

**Total APIs**: 4 (OpenStreetMap, TuGo, OpenWeather, LLM)
**Total Time**: ~6-9 seconds (with travel advisory)
**Total Cost**: ~$0.011 per analysis

---

# Multi-Location Itinerary Workflow ⭐ NEW

## Overview

The multi-location mode allows analyzing weather for multiple destinations with dates, perfect for travel planning. Key features:
- ✅ **Rate Limited**: 1.5s delays for geocoding, 1.25s for weather API
- ✅ **Cost Optimized**: Single LLM call for all locations (67% cheaper!)
- ✅ **Travel Focused**: Consolidated packing and recommendations

---

## Multi-Location Complete Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INPUT (ITINERARY)                       │
│                                                                   │
│   python main.py --itinerary "2026-01-10:Tokyo,                │
│                                2026-01-15:Paris,                │
│                                2026-01-20:New York"             │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  STEP 1: INPUT VALIDATION                        │
│                     (main.py)                                    │
│                                                                   │
│  • Load environment variables (.env)                             │
│  • Validate API keys (OpenWeather, Google/Anthropic/OpenAI)     │
│  • Parse itinerary string into date-location pairs              │
│  • Initialize WeatherAgent                                       │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│         STEP 2: BATCH GEOCODING (with rate limiting)            │
│           (src/geocoding.py - geocode_batch)                    │
│                                                                   │
│  For each location in itinerary:                                 │
│    ┌──────────────────────────────────────────────┐            │
│    │ OpenStreetMap Nominatim API Call             │            │
│    │                                               │            │
│    │ Call 1: "Tokyo"                               │            │
│    │   → (35.6769, 139.7639, "東京都, 日本")       │            │
│    │                                               │            │
│    │ ⏱️ WAIT 1.5 SECONDS (rate limit)             │            │
│    │                                               │            │
│    │ Call 2: "Paris"                               │            │
│    │   → (48.8535, 2.3484, "Paris, France")       │            │
│    │                                               │            │
│    │ ⏱️ WAIT 1.5 SECONDS (rate limit)             │            │
│    │                                               │            │
│    │ Call 3: "New York"                            │            │
│    │   → (40.7127, -74.0060, "NYC, NY, USA")      │            │
│    │                                               │            │
│    │ Cost: FREE (all geocoding calls)             │            │
│    │ Time: ~5.9s for 3 locations                  │            │
│    └──────────────────────────────────────────────┘            │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│       STEP 3: BATCH WEATHER DATA RETRIEVAL (with rate limiting) │
│         (src/weather_client.py - OpenWeatherClient)             │
│                                                                   │
│  For each geocoded location:                                     │
│    ┌──────────────────────────────────────────────┐            │
│    │ OpenWeather One Call API 3.0                 │            │
│    │                                               │            │
│    │ Call 1: Tokyo coordinates                    │            │
│    │   → Current, Hourly, Daily, Alerts           │            │
│    │                                               │            │
│    │ ⏱️ WAIT 1.25 SECONDS (rate limit)            │            │
│    │                                               │            │
│    │ Call 2: Paris coordinates                    │            │
│    │   → Current, Hourly, Daily, Alerts           │            │
│    │                                               │            │
│    │ ⏱️ WAIT 1.25 SECONDS (rate limit)            │            │
│    │                                               │            │
│    │ Call 3: New York coordinates                 │            │
│    │   → Current, Hourly, Daily, Alerts           │            │
│    │                                               │            │
│    │ Cost: ~$0.003 (3 × $0.001)                   │            │
│    │ Time: ~3.4s for 3 locations                  │            │
│    └──────────────────────────────────────────────┘            │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│       STEP 4: DATA EXTRACTION & COMBINED FORMATTING             │
│       (src/weather_agent.py - _extract_itinerary_summary)       │
│                                                                   │
│  For each location, extract and format:                          │
│    ┌────────────────────────────────────────────────┐          │
│    │ === TRAVEL ITINERARY WEATHER ANALYSIS ===       │          │
│    │                                                 │          │
│    │ ENTRY 1: 2026-01-10 - Tokyo, Japan             │          │
│    │ Coordinates: (35.6769, 139.7639)               │          │
│    │ CURRENT WEATHER:                                │          │
│    │   Temperature: 11.58°C                          │          │
│    │   Condition: Clear sky                          │          │
│    │ 7-DAY FORECAST:                                 │          │
│    │   Sun 01/05: 6-12°C, Light rain, Rain: 41%     │          │
│    │   ...                                           │          │
│    │                                                 │          │
│    │ ENTRY 2: 2026-01-15 - Paris, France            │          │
│    │ [Similar format]                                │          │
│    │                                                 │          │
│    │ ENTRY 3: 2026-01-20 - New York, USA            │          │
│    │ [Similar format]                                │          │
│    └────────────────────────────────────────────────┘          │
│                                                                   │
│  Output: Combined summary for ALL locations                      │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│          STEP 5: SINGLE AI ANALYSIS (COST OPTIMIZED!)           │
│       (src/weather_agent.py - _get_itinerary_llm_analysis)      │
│                                                                   │
│  ⚡ SINGLE LLM API CALL for ALL locations                       │
│                                                                   │
│  System Prompt:                                                  │
│  ┌──────────────────────────────────────────────────┐          │
│  │ "You are a travel weather analyst. Analyze       │          │
│  │ weather for multiple destinations and provide:   │          │
│  │  1. Summary by Location (date, temp, conditions) │          │
│  │  2. Overall Trip Weather Assessment              │          │
│  │  3. Packing & Travel Recommendations"            │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                   │
│  User Prompt:                                                    │
│  ┌──────────────────────────────────────────────────┐          │
│  │ "Analyze this travel itinerary:                  │          │
│  │  [Combined summary for ALL 3 locations]"         │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                   │
│  LLM Processing:                                                 │
│    • Analyzes each destination individually                      │
│    • Compares weather across locations                           │
│    • Identifies best/worst conditions                            │
│    • Generates CONSOLIDATED packing list                         │
│    • Provides travel-specific advice                             │
│                                                                   │
│  Cost: ~$0.01 (SINGLE call for all locations!)                  │
│  Time: ~2-3 seconds                                              │
│                                                                   │
│  💰 COST SAVINGS: 67% cheaper per location vs single mode!      │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  STEP 6: FORMAT OUTPUT                           │
│              (src/weather_agent.py)                              │
│                                                                   │
│  LLM returns travel-optimized analysis:                          │
│                                                                   │
│  ┌────────────────────────────────────────────────┐            │
│  │ ## 📍 Weather by Destination                   │            │
│  │                                                 │            │
│  │ ### 2026-01-10: Tokyo, Japan                   │            │
│  │ • Temperature: 8-12°C, Clear and cold          │            │
│  │ • Recommendations: Warm jacket, etc.           │            │
│  │                                                 │            │
│  │ ### 2026-01-15: Paris, France                  │            │
│  │ • Temperature: 5-9°C, Overcast with drizzle    │            │
│  │ • Recommendations: Waterproof jacket, etc.     │            │
│  │                                                 │            │
│  │ ### 2026-01-20: New York, USA                  │            │
│  │ • Temperature: -2-4°C, Cold with possible snow │            │
│  │ • Recommendations: Heavy coat, boots, etc.     │            │
│  │                                                 │            │
│  │ ## 🌤️ Overall Trip Weather Assessment          │            │
│  │ • Best weather: Tokyo (mildest)                │            │
│  │ • Coldest: New York (below freezing)           │            │
│  │ • Wettest: Paris (rain likely)                 │            │
│  │                                                 │            │
│  │ ## 🎒 Packing & Travel Recommendations         │            │
│  │ Essential Items (for all destinations):        │            │
│  │ • Layered clothing (temps -2°C to 12°C)        │            │
│  │ • Waterproof jacket and umbrella               │            │
│  │ • Heavy winter coat for New York               │            │
│  │                                                 │            │
│  │ Travel Considerations:                          │            │
│  │ • Allow extra time in Paris (rain delays)      │            │
│  │ • Monitor NYC weather (snow/flight delays)     │            │
│  └────────────────────────────────────────────────┘            │
└────────────────────────┬──────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 7: DISPLAY TO USER                        │
│                      (main.py)                                   │
│                                                                   │
│  Print comprehensive travel weather analysis to console          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Multi-Location API Call Summary

**For 3 Locations**:

| Step | API | Calls | Rate Limit | Time | Cost |
|------|-----|-------|------------|------|------|
| 2 | OpenStreetMap | 3 | 1.5s delays | ~5.9s | FREE |
| 3 | OpenWeather | 3 | 1.25s delays | ~3.4s | $0.003 |
| 5 | LLM | **1** | None | ~3s | $0.01 |

**Total Time**: ~23-24 seconds for 3 locations
**Total Cost**: ~$0.013 (~$0.004 per location - **67% cheaper!**)

**Key Optimization**: Single LLM call for all locations instead of 3 separate calls!

---

## Rate Limiting Details

### Why Rate Limiting is Critical

1. **OpenStreetMap Nominatim**:
   - Usage policy requires max 1 request per second
   - We use 1.5s to be conservative and avoid throttling
   - Implemented at class level to work across all instances

2. **OpenWeather API**:
   - Prevents hitting rate limits
   - Ensures stable performance
   - 1.25s provides buffer for reliability

### Implementation

Both clients use class-level rate limiting:

```python
class GeocodingService:
    RATE_LIMIT_DELAY = 1.5
    _last_request_time = 0  # Shared across instances

    def _enforce_rate_limit(self):
        current_time = time.time()
        time_since_last = current_time - GeocodingService._last_request_time

        if time_since_last < self.RATE_LIMIT_DELAY:
            time.sleep(self.RATE_LIMIT_DELAY - time_since_last)

        GeocodingService._last_request_time = time.time()
```

---

## Multi-Location Data Flow

```
User: --itinerary "date1:loc1,date2:loc2,date3:loc3"
    ↓
Parse into [(date1, loc1), (date2, loc2), (date3, loc3)]
    ↓
┌─── Geocode Batch ───┐
│ Geocode loc1        │
│   ⏱️ Wait 1.5s      │
│ Geocode loc2        │
│   ⏱️ Wait 1.5s      │
│ Geocode loc3        │
└─────────────────────┘
    ↓
Geocode Results: [(lat1,lon1,name1), (lat2,lon2,name2), (lat3,lon3,name3)]
    ↓
┌─── Fetch Weather Batch ───┐
│ Fetch weather(lat1, lon1) │
│   ⏱️ Wait 1.25s            │
│ Fetch weather(lat2, lon2) │
│   ⏱️ Wait 1.25s            │
│ Fetch weather(lat3, lon3) │
└───────────────────────────┘
    ↓
Weather Results: [data1, data2, data3]
    ↓
Format Combined Summary
    ↓
┌─── Single LLM Call ───┐
│ LLM.invoke(           │
│   combined_summary    │
│   for ALL 3 locations │
│ )                     │
└───────────────────────┘
    ↓
Comprehensive Travel Analysis
    ↓
Display to User
```

---

## Cost Comparison: Single vs Multi-Location

### Single Location Mode (Traditional)
```bash
python main.py --location "Tokyo"
```
- 1 geocoding call: FREE
- 1 weather call: $0.001
- 1 LLM call: $0.01
- **Total: $0.011 per location**

### Multi-Location Mode (3 locations)
```bash
python main.py --itinerary "2026-01-10:Tokyo,2026-01-15:Paris,2026-01-20:NYC"
```
- 3 geocoding calls: FREE
- 3 weather calls: $0.003
- **1 LLM call**: $0.01 (for ALL 3!)
- **Total: $0.013 for 3 locations**
- **Per location: $0.004 (67% cheaper!)**

### Cost Savings at Scale

| Locations | Single Mode | Multi Mode | Savings |
|-----------|-------------|------------|---------|
| 1 | $0.011 | $0.011 | 0% |
| 2 | $0.022 | $0.012 | 45% |
| 3 | $0.033 | $0.013 | 61% |
| 5 | $0.055 | $0.015 | 73% |
| 10 | $0.110 | $0.020 | 82% |

**The more locations, the greater the savings!**

---

## Multi-Location File Structure & Responsibilities

```
main.py
├── Parse --itinerary argument
├── Split into date-location pairs
├── Validate input format
├── Route to analyze_weather_itinerary()
└── Display results

src/weather_agent.py (WeatherAgent)
├── analyze_weather_itinerary()          [NEW: Orchestrates multi-location]
│   ├── Step 1: Batch geocode all locations
│   ├── Step 2: Batch fetch weather for all
│   ├── Step 3: Extract combined summary
│   └── Step 4: Single LLM call
├── _extract_itinerary_summary()         [NEW: Format all locations]
└── _get_itinerary_llm_analysis()        [NEW: Travel-focused prompt]

src/geocoding.py (GeocodingService)
├── geocode()                            [With rate limiting]
├── geocode_batch()                      [NEW: Batch with delays]
└── _enforce_rate_limit()                [NEW: 1.5s delay enforcer]

src/weather_client.py (OpenWeatherClient)
├── get_weather()                        [With rate limiting]
└── _enforce_rate_limit()                [NEW: 1.25s delay enforcer]
```

---

## Error Handling in Multi-Location Mode

### Graceful Degradation

If one location fails, the system continues processing others:

```
ENTRY 1: 2026-01-10 - Tokyo, Japan
✓ Weather data retrieved successfully

ENTRY 2: 2026-01-15 - InvalidCity123XYZ999
❌ Could not geocode location 'InvalidCity123XYZ999'

ENTRY 3: 2026-01-20 - New York, USA
✓ Weather data retrieved successfully
```

The LLM then explains the issue and provides guidance:

```markdown
### 2026-01-15 - InvalidCity123XYZ999
*   **Temperature:** N/A
*   **Key Conditions:** N/A
*   **Recommendations:** The provided location "InvalidCity123XYZ999"
    could not be geocoded. Please verify and provide the correct
    destination details for this date.
```

---

## Example: Multi-Location Complete Trace

**Command**:
```bash
python main.py --itinerary "2026-01-10:Tokyo,2026-01-15:Paris,2026-01-20:New York" --units metric --llm google
```

**Execution Trace**:
```
[0.0s] START - Load .env, validate API keys
[0.1s] Initialize WeatherAgent with Google Gemini
[0.2s] Parse itinerary: 3 date-location pairs
[0.3s] Batch geocode START
[0.3s]   Geocode "Tokyo"
[2.5s]   ⏱️ Rate limit delay (1.5s)
[2.5s]   Geocode "Paris"
[4.7s]   ⏱️ Rate limit delay (1.5s)
[4.7s]   Geocode "New York"
[6.0s] Batch geocode COMPLETE - 3 locations
[6.1s] Batch weather fetch START
[6.1s]   Fetch weather for Tokyo
[7.8s]   ⏱️ Rate limit delay (1.25s)
[7.8s]   Fetch weather for Paris
[9.3s]   ⏱️ Rate limit delay (1.25s)
[9.3s]   Fetch weather for New York
[10.5s] Batch weather fetch COMPLETE - 3 locations
[10.6s] Extract combined weather summary
[10.7s] Send combined summary to Google Gemini (SINGLE call)
[21.0s] Received comprehensive travel analysis
[21.1s] Display formatted analysis to user
[21.2s] COMPLETE
```

**Total Time**: ~21 seconds
**API Calls**:
- Geocoding: 3 calls (with 1.5s delays)
- Weather: 3 calls (with 1.25s delays)
- LLM: **1 call** (for all 3 locations!)
**Total Cost**: ~$0.013

---

## Summary: Multi-Location Benefits

The multi-location itinerary mode provides:

1. **Cost Optimization** 💰
   - 67% cheaper per location (for 3+ locations)
   - Single LLM call for all locations
   - Scales exceptionally well

2. **Rate Limiting** ⏱️
   - Automatic 1.5s delays for geocoding
   - Automatic 1.25s delays for weather API
   - API-compliant and reliable

3. **Travel-Focused Analysis** ✈️
   - Date-specific weather for each destination
   - Cross-location comparisons
   - Consolidated packing recommendations
   - Travel considerations and warnings

4. **Robust Error Handling** 🛡️
   - Continues processing if one location fails
   - Clear error messages in output
   - Graceful degradation

5. **User Experience** 🎯
   - Simple input format: `date:location,date:location`
   - Comprehensive single output
   - Actionable travel advice

**Perfect for trip planning!** 🌍✈️

---

## Mode Comparison

| Feature | Single Location | Multi-Location Itinerary |
|---------|----------------|-------------------------|
| **Input** | `--location "Tokyo"` | `--itinerary "date:Tokyo,date:Paris"` |
| **Geocoding** | 1 call | N calls with 1.5s delays |
| **Weather API** | 1 call | N calls with 1.25s delays |
| **LLM Calls** | 1 | **1** (optimized!) |
| **Output Focus** | Single location details | Travel planning & comparison |
| **Cost (3 locs)** | $0.033 | $0.013 (67% cheaper!) |
| **Time (3 locs)** | ~17s (3× ~5.7s) | ~21s (batched) |
| **Use Case** | Local weather check | Trip planning |
