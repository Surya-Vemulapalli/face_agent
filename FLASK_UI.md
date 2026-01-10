# Weather Agent - Flask Web Interface

## Overview

The Flask web interface provides a user-friendly way to interact with the Weather Agent through a browser. Users can analyze weather for single locations or plan multi-location itineraries with travel advisories.

## Features

### Single Location Analysis
- Enter any city name or location
- Get AI-powered weather analysis
- Receive travel advisory information (if enabled)
- Choose between metric, imperial, or standard units
- Select LLM provider (Google Gemini, Anthropic Claude, or OpenAI GPT-4)

### Multi-Location Itinerary
- Plan trips with multiple destinations
- Add dates for each location
- Get comprehensive travel weather analysis
- Receive consolidated packing recommendations
- View travel safety information for all destinations
- Single LLM call optimizes costs

### Real-time Status
- API key availability indicators
- Clear visual feedback during analysis
- Error handling with user-friendly messages
- Responsive design for mobile and desktop

## Installation

### Prerequisites
Same as the CLI version:
- Python 3.9+
- OpenWeather API key (required)
- At least one LLM API key (Google, Anthropic, or OpenAI)
- TuGo Travel Advisory API key (optional)

### Install Dependencies

```bash
# Install all requirements including Flask
pip install -r requirements.txt
```

Flask and its dependencies will be installed automatically.

## Configuration

Use the same `.env` file as the CLI application:

```bash
# Required
OPENWEATHER_API_KEY=your_openweather_key

# At least one LLM API key required
GOOGLE_API_KEY=your_google_key
ANTHROPIC_API_KEY=your_anthropic_key  # optional
OPENAI_API_KEY=your_openai_key        # optional

# Optional - for travel advisories
TUGO_API_KEY=your_tugo_key
```

## Running the Application

### Start the Flask Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

### Startup Output

```
============================================================
🌤️  Weather Agent - Flask Web Interface
============================================================

API Keys Status:
  OpenWeather: ✓ Enabled
  Google (Gemini): ✓ Enabled
  Anthropic (Claude): ✗ Missing (optional)
  OpenAI (GPT): ✗ Missing (optional)
  TuGo Travel Advisory: ✓ Enabled

Starting server...
Open http://localhost:5000 in your browser
============================================================
```

### Access the Interface

Open your browser and navigate to:
- **Local:** http://localhost:5000
- **Network:** http://YOUR_IP:5000

## Usage

### Single Location Analysis

1. Select "Single Location" mode
2. Enter a location (e.g., "Tokyo, Japan")
3. Choose LLM provider and units
4. Click "Analyze Weather"
5. View AI-generated analysis with recommendations

### Multi-Location Itinerary

1. Select "Multi-Location Itinerary" mode
2. Enter date and location for first destination
3. Click "+ Add Location" for additional destinations
4. Choose LLM provider and units
5. Click "Analyze Itinerary"
6. View comprehensive travel weather analysis

### API Status

The dashboard shows real-time status of all API keys:
- **✓ Green:** API key configured and ready
- **ℹ️ Yellow:** Optional API (not configured)
- **✗ Red:** Required API missing

## API Endpoints

The Flask application exposes several REST API endpoints:

### POST /api/analyze-single
Analyze weather for a single location.

**Request Body:**
```json
{
  "location": "Tokyo, Japan",
  "llm_provider": "google",
  "units": "metric"
}
```

**Response:**
```json
{
  "success": true,
  "location": "Tokyo, Japan",
  "analysis": "AI-generated analysis...",
  "travel_advisory_enabled": true
}
```

### POST /api/analyze-itinerary
Analyze weather for multiple locations.

**Request Body:**
```json
{
  "itinerary": [
    {"date": "2026-01-10", "location": "Tokyo, Japan"},
    {"date": "2026-01-15", "location": "Paris, France"}
  ],
  "llm_provider": "google",
  "units": "metric"
}
```

**Response:**
```json
{
  "success": true,
  "itinerary": [...],
  "analysis": "AI-generated analysis...",
  "travel_advisory_enabled": true
}
```

### POST /api/geocode
Geocode a location to get coordinates.

**Request Body:**
```json
{
  "location": "Tokyo, Japan"
}
```

**Response:**
```json
{
  "success": true,
  "latitude": 35.6769,
  "longitude": 139.7639,
  "display_name": "東京都, 日本"
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "api_keys": {
    "openweather": true,
    "google": true,
    "anthropic": false,
    "openai": false,
    "tugo": true
  },
  "timestamp": "2026-01-06T12:00:00"
}
```

## Project Structure

```
.
├── app.py                    # Flask application entry point
├── templates/
│   └── index.html            # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css         # Application styles
│   └── js/
│       └── app.js            # Frontend JavaScript
└── src/                      # Weather Agent source code
    ├── weather_agent.py
    ├── weather_client.py
    ├── geocoding.py
    └── travel_advisory.py
```

## Configuration Options

### Development Mode

The app runs in debug mode by default (for development):

```python
# app.py
app.run(debug=True, host='0.0.0.0', port=5000)
```

### Production Mode

For production, disable debug mode and use a production server:

```python
# app.py
app.run(debug=False, host='0.0.0.0', port=5000)
```

Or use Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Custom Port

Change the port in `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

## Features in Detail

### Responsive Design
- Mobile-friendly interface
- Adapts to screen size automatically
- Touch-optimized controls

### Real-time Feedback
- Loading indicators during analysis
- Progress messages
- Error notifications
- Success confirmations

### Smart Defaults
- Minimum date set to today
- Sensible default values
- Form validation

### User Experience
- Clean, modern interface
- Intuitive navigation
- Clear call-to-actions
- Helpful placeholders and hints

## Troubleshooting

### Port Already in Use

If port 5000 is already in use:

```bash
# Find process using port 5000
netstat -ano | findstr :5000  # Windows
lsof -i :5000                 # Linux/Mac

# Kill the process or change port in app.py
```

### API Key Errors

If you see "No LLM API key found" error:
- Check `.env` file exists
- Verify at least one LLM key is set
- Restart the Flask server

### Import Errors

If you see "ModuleNotFoundError":
```bash
# Ensure all dependencies are installed
pip install -r requirements.txt

# Verify Flask is installed
pip show flask
```

### Templates Not Found

If you see "TemplateNotFound" error:
- Ensure `templates/` directory exists
- Verify `index.html` is in `templates/`
- Check file permissions

## Performance

### Single Location Analysis
- Geocoding: ~1-2 seconds
- Weather data: ~1-2 seconds
- Travel advisory: ~1-2 seconds (if enabled)
- LLM analysis: ~2-3 seconds
- **Total: ~6-9 seconds**

### Multi-Location Itinerary (3 locations)
- Geocoding: ~4.5 seconds (with rate limiting)
- Weather data: ~3.75 seconds (with rate limiting)
- Travel advisories: ~1.5 seconds (with rate limiting)
- LLM analysis: ~2-3 seconds
- **Total: ~12-14 seconds**

## Security Considerations

### API Keys
- Never commit `.env` file to version control
- Use environment variables in production
- Rotate keys regularly
- Monitor API usage

### Production Deployment
- Use HTTPS (SSL/TLS)
- Set `SECRET_KEY` to strong random value
- Disable debug mode
- Use production WSGI server (Gunicorn, uWSGI)
- Implement rate limiting
- Add authentication if needed

### CORS
If accessing from different domains, add Flask-CORS:

```bash
pip install flask-cors
```

```python
from flask_cors import CORS
CORS(app)
```

## Deployment

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:

```bash
docker build -t weather-agent .
docker run -p 5000:5000 --env-file .env weather-agent
```

### Cloud Deployment

The Flask app can be deployed to:
- **Heroku:** Use `Procfile`
- **AWS:** Elastic Beanstalk or ECS
- **Google Cloud:** App Engine or Cloud Run
- **Azure:** App Service
- **DigitalOcean:** App Platform

Example `Procfile` for Heroku:
```
web: gunicorn app:app
```

## Future Enhancements

Potential improvements:
- [ ] User accounts and saved locations
- [ ] Historical weather data
- [ ] Weather alerts and notifications
- [ ] Export results to PDF
- [ ] Share analysis via link
- [ ] Comparison mode (multiple locations)
- [ ] Interactive maps
- [ ] Weather charts and graphs
- [ ] Mobile app version
- [ ] API rate limiting
- [ ] Caching layer

## Comparison: CLI vs Web UI

| Feature | CLI | Web UI |
|---------|-----|--------|
| **Ease of Use** | Command-line | Browser-based |
| **Installation** | Python only | Python + Flask |
| **Interface** | Terminal | Visual web interface |
| **Accessibility** | Developers | Everyone |
| **Automation** | Easy (scripts) | Possible (API) |
| **Remote Access** | SSH required | Browser from anywhere |
| **Multi-user** | No | Yes (with auth) |
| **Mobile Friendly** | No | Yes |

## Support

For issues or questions:
- Check troubleshooting section
- Review main [README.md](README.md)
- See [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
- Report issues on GitHub

## License

Same as the main Weather Agent project.

---

**Built with Flask, Python, and Claude Code**
