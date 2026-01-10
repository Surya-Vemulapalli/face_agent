"""Test script to list available Google Gemini models."""
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))


import os
from dotenv import load_dotenv
import google.genai as genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("Error: GOOGLE_API_KEY not found in .env")
    exit(1)

client = genai.Client(api_key=api_key)

print("Available Google Gemini models:")
print("="*60)

models = client.models.list()
for model in models:
    if 'gemini' in model.name.lower():
        print(f"- {model.name}")
        print(f"  Display Name: {model.display_name if hasattr(model, 'display_name') else 'N/A'}")
        print()
