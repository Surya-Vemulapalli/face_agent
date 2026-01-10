"""Flask web application for Weather Agent.

This module provides a web interface for the Weather Agent, allowing users to:
- Get weather analysis for single locations
- Plan multi-location itineraries with travel advisories
- Choose different LLM providers and models
- View results in a user-friendly format
"""

import os
import sys
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.dirname(__file__))

from src.weather_agent import WeatherAgent
from src.geocoding import GeocodingService

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)

# Check API key availability
def check_api_keys():
    """Check which API keys are available."""
    return {
        'openweather': bool(os.getenv('OPENWEATHER_API_KEY')),
        'google': bool(os.getenv('GOOGLE_API_KEY')),
        'anthropic': bool(os.getenv('ANTHROPIC_API_KEY')),
        'openai': bool(os.getenv('OPENAI_API_KEY')),
        'tugo': bool(os.getenv('TUGO_API_KEY'))
    }

@app.route('/')
def index():
    """Render the main page."""
    api_keys = check_api_keys()
    return render_template('index.html', api_keys=api_keys)

@app.route('/api/analyze-single', methods=['POST'])
def analyze_single():
    """Analyze weather for a single location."""
    try:
        data = request.json
        location = data.get('location')
        llm_provider = data.get('llm_provider', 'google')
        units = data.get('units', 'metric')

        if not location:
            return jsonify({'error': 'Location is required'}), 400

        # Check if TuGo API key is available
        enable_travel_advisory = bool(os.getenv('TUGO_API_KEY'))

        # Initialize agent
        agent = WeatherAgent(
            llm_provider=llm_provider,
            units=units,
            enable_travel_advisory=enable_travel_advisory
        )

        # Analyze weather
        result = agent.analyze_weather_by_location(location)

        return jsonify({
            'success': True,
            'location': location,
            'analysis': result,
            'travel_advisory_enabled': enable_travel_advisory
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-itinerary', methods=['POST'])
def analyze_itinerary():
    """Analyze weather for multi-location itinerary."""
    try:
        data = request.json
        itinerary = data.get('itinerary', [])
        llm_provider = data.get('llm_provider', 'google')
        units = data.get('units', 'metric')

        if not itinerary or len(itinerary) == 0:
            return jsonify({'error': 'Itinerary is required'}), 400

        # Parse itinerary into (date, location) tuples
        parsed_itinerary = []
        for item in itinerary:
            date_str = item.get('date')
            location_str = item.get('location')

            if not date_str or not location_str:
                return jsonify({'error': 'Each itinerary item must have date and location'}), 400

            parsed_itinerary.append((date_str, location_str))

        # Check if TuGo API key is available
        enable_travel_advisory = bool(os.getenv('TUGO_API_KEY'))

        # Initialize agent
        agent = WeatherAgent(
            llm_provider=llm_provider,
            units=units,
            enable_travel_advisory=enable_travel_advisory
        )

        # Analyze itinerary
        result = agent.analyze_weather_itinerary(parsed_itinerary)

        return jsonify({
            'success': True,
            'itinerary': itinerary,
            'analysis': result,
            'travel_advisory_enabled': enable_travel_advisory
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/geocode', methods=['POST'])
def geocode():
    """Geocode a location to get coordinates."""
    try:
        data = request.json
        location = data.get('location')

        if not location:
            return jsonify({'error': 'Location is required'}), 400

        geocoder = GeocodingService()
        result = geocoder.geocode(location)

        if result:
            lat, lon, display_name = result
            return jsonify({
                'success': True,
                'latitude': lat,
                'longitude': lon,
                'display_name': display_name
            })
        else:
            return jsonify({'error': 'Could not geocode location'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint."""
    api_keys = check_api_keys()

    return jsonify({
        'status': 'healthy',
        'api_keys': api_keys,
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    # Check for required API keys
    if not os.getenv('OPENWEATHER_API_KEY'):
        print("ERROR: OPENWEATHER_API_KEY not found in environment")
        print("Please set it in your .env file")
        sys.exit(1)

    # Check for at least one LLM API key
    if not (os.getenv('GOOGLE_API_KEY') or os.getenv('ANTHROPIC_API_KEY') or os.getenv('OPENAI_API_KEY')):
        print("ERROR: No LLM API key found")
        print("Please set at least one of: GOOGLE_API_KEY, ANTHROPIC_API_KEY, OPENAI_API_KEY")
        sys.exit(1)

    print("="*60)
    print("🌤️  Weather Agent - Flask Web Interface")
    print("="*60)
    print()
    print("API Keys Status:")
    api_keys = check_api_keys()
    print(f"  OpenWeather: {'✓ Enabled' if api_keys['openweather'] else '✗ Missing'}")
    print(f"  Google (Gemini): {'✓ Enabled' if api_keys['google'] else '✗ Missing'}")
    print(f"  Anthropic (Claude): {'✓ Enabled' if api_keys['anthropic'] else '✗ Missing (optional)'}")
    print(f"  OpenAI (GPT): {'✓ Enabled' if api_keys['openai'] else '✗ Missing (optional)'}")
    print(f"  TuGo Travel Advisory: {'✓ Enabled' if api_keys['tugo'] else 'ℹ️  Disabled (optional)'}")
    print()
    print("Starting server...")
    print("Open http://localhost:5000 in your browser")
    print("="*60)
    print()

    app.run(debug=True, host='0.0.0.0', port=5000)
