"""Check error handling in itinerary."""

from src.weather_agent import WeatherAgent
from dotenv import load_dotenv

load_dotenv()

agent = WeatherAgent(llm_provider='google', units='metric')

itinerary = [
    ('2026-01-10', 'Tokyo'),
    ('2026-01-15', 'InvalidCity123XYZ999')
]

print("Testing itinerary with invalid location...")
analysis = agent.analyze_weather_itinerary(itinerary)

print("\n" + "="*80)
print("CHECKING FOR ERROR INDICATORS")
print("="*80)

# Check for various error indicators
checks = {
    'Contains "Could not geocode"': 'Could not geocode' in analysis,
    'Contains "error" (case-insensitive)': 'error' in analysis.lower(),
    'Contains "InvalidCity"': 'InvalidCity' in analysis,
    'Contains "invalidcity" (case-insensitive)': 'invalidcity' in analysis.lower(),
}

for check, result in checks.items():
    status = "✓" if result else "✗"
    print(f"{status} {check}: {result}")

print("\n" + "="*80)
print("FULL ANALYSIS OUTPUT")
print("="*80)
print(analysis)
