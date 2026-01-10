# Weather Agent Test Suite

This directory contains comprehensive tests for the Weather Agent project.

## Test Files

### API Integration Tests
- **[test_weather_api.py](test_weather_api.py)** - OpenWeather API integration tests
- **[test_geocoding.py](test_geocoding.py)** - Geocoding service tests (OpenStreetMap)
- **[test_travel_advisory.py](test_travel_advisory.py)** - TuGo Travel Advisory API tests

### Functionality Tests
- **[test_multi_location.py](test_multi_location.py)** - Multi-location itinerary functionality and rate limiting
- **[test_edge_cases.py](test_edge_cases.py)** - Comprehensive edge case validation (68 tests)
- **[test_full_agent.py](test_full_agent.py)** - End-to-end agent functionality tests
- **[test_full_system.py](test_full_system.py)** - Full system integration tests

### Setup & Validation Tests
- **[test_setup.py](test_setup.py)** - Initial environment and API key validation
- **[test_error_check.py](test_error_check.py)** - Error handling validation
- **[test_google_models.py](test_google_models.py)** - Google Gemini model tests
- **[test_openstreetmap.py](test_openstreetmap.py)** - OpenStreetMap API specific tests

## Running Tests

### Run All Tests
```bash
# From project root directory
python -m tests.test_weather_api
python -m tests.test_multi_location
python -m tests.test_travel_advisory
python -m tests.test_edge_cases
```

### Run Individual Tests
```bash
# Weather API test
python tests/test_weather_api.py

# Multi-location functionality
python tests/test_multi_location.py

# Travel advisory integration
python tests/test_travel_advisory.py

# Comprehensive edge cases
python tests/test_edge_cases.py

# Geocoding service
python tests/test_geocoding.py

# Setup validation
python tests/test_setup.py
```

## Test Coverage

### API Integration (3 tests)
- ✅ OpenWeather One Call API 3.0
- ✅ OpenStreetMap Nominatim (Geocoding)
- ✅ TuGo Travel Advisory API

### Rate Limiting (3 services)
- ✅ Geocoding: 1.5s delays verified
- ✅ Weather API: 1.25s delays verified
- ✅ Travel Advisory: 0.5s delays verified

### Edge Cases (68 tests)
- ✅ Invalid inputs (empty strings, None values, special characters)
- ✅ Boundary conditions (extreme coordinates, invalid dates)
- ✅ Error handling (API failures, timeouts, malformed data)
- ✅ Data validation (location formats, date formats)

### Multi-Location Features
- ✅ Itinerary parsing and validation
- ✅ Batch geocoding with rate limiting
- ✅ Batch weather fetching with rate limiting
- ✅ Batch travel advisory fetching
- ✅ Single LLM call optimization
- ✅ Graceful error handling

### LLM Integration
- ✅ Google Gemini models
- ✅ Anthropic Claude (if API key available)
- ✅ OpenAI GPT (if API key available)
- ✅ Model switching and fallback

## Prerequisites

### Required Environment Variables
```bash
# OpenWeather API (required)
OPENWEATHER_API_KEY=your_key_here

# LLM API Keys (at least one required)
GOOGLE_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here  # optional
OPENAI_API_KEY=your_key_here     # optional

# TuGo Travel Advisory (optional)
TUGO_API_KEY=your_key_here
```

### Dependencies
All test dependencies are included in the main [requirements.txt](../requirements.txt):
- `requests` - HTTP requests
- `python-dotenv` - Environment variable management
- `tenacity` - Retry logic
- `langchain` - LLM integration
- `pydantic` - Data validation

## Test Results

### Current Status (as of 2026-01-06)
- ✅ **68/68 edge case tests passing** (100% pass rate)
- ✅ **Multi-location tests passing** (rate limiting verified)
- ✅ **API integration tests passing** (weather, geocoding, advisory)
- ✅ **Zero critical failures**
- ✅ **Graceful degradation verified**

### Known Issues
1. **Japanese Characters in URLs**: Geocoded Japanese location names cause URL encoding issues with TuGo API
   - Status: Expected behavior, handled gracefully
   - Impact: Advisory fails but agent continues processing

2. **API Rate Limits**: Tests enforce rate limiting, may take time to complete
   - Status: By design
   - Impact: Tests take ~10-20 seconds due to required delays

## Adding New Tests

When adding new tests:
1. Create a new file: `test_<feature_name>.py`
2. Add path setup at the top:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
```
3. Import required modules from `src/`
4. Follow naming convention: `test_<functionality>()`
5. Include descriptive docstrings
6. Add comprehensive assertions
7. Update this README with new test description

## Continuous Integration

These tests are designed to validate:
- API connectivity and authentication
- Rate limiting compliance
- Error handling robustness
- Multi-API orchestration
- LLM integration stability
- Edge case coverage

Run before:
- Committing code changes
- Creating pull requests
- Deploying to production
- Making API changes

## Troubleshooting

### Import Errors
If you see `ModuleNotFoundError: No module named 'src'`:
- Ensure you're running from project root: `python tests/test_name.py`
- Check that `sys.path.insert()` is at the top of the test file

### API Key Errors
If tests fail with API key errors:
- Verify `.env` file exists in project root
- Check all required API keys are set
- Ensure `.env` is loaded before tests run

### Rate Limit Errors
If you hit rate limits:
- Tests include automatic delays
- Wait a few minutes between test runs
- Consider increasing delay values in client code

## Contributing

When contributing tests:
1. Test both success and failure cases
2. Include edge cases
3. Verify rate limiting
4. Test error handling
5. Add documentation
6. Ensure tests are idempotent
7. Clean up any test artifacts

---

For more information, see the main [README.md](../README.md) and [IMPLEMENTATION_SUMMARY.md](../IMPLEMENTATION_SUMMARY.md).
