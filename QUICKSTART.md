# Quick Start Guide

Get up and running with the Facebook Marketplace Agent in 5 minutes!

## Step 1: Install Dependencies

```bash
# Create and activate virtual environment
python -m venv .venv

# On Windows:
.venv\Scripts\activate

# On Mac/Linux:
source .venv/bin/activate

# Install packages
pip install -r requirements.txt
```

## Step 2: Configure Environment

```bash
# Copy example environment file
cp .env.example .env
```

Edit `.env` and add your credentials:

```bash
# Choose one LLM provider
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...

# Facebook API
FACEBOOK_ACCESS_TOKEN=your_token_here

# Your home location (for distance calculations)
HOME_LATITUDE=37.7749
HOME_LONGITUDE=-122.4194
```

**Find your coordinates**: Search "what is my latitude and longitude" on Google

## Step 3: Get Facebook Access Token

### Option A: Graph API Explorer (Quick)
1. Go to https://developers.facebook.com/tools/explorer/
2. Select your app (or create one)
3. Click "Generate Access Token"
4. Add permissions: `marketplace_api`, `user_location`
5. Copy the token to `.env`

### Option B: Create App (Production)
1. Go to https://developers.facebook.com/
2. Create a new app
3. Add "Marketplace" product
4. Generate a long-lived token
5. Request necessary permissions

**Note**: Facebook Marketplace API access may require approval.

## Step 4: Customize Configuration

Edit `config.yaml` to match your preferences:

```yaml
# Quick customization example
search_config:
  time_window_hours: 24      # Search last 24 hours
  max_distance_miles: 30     # Within 30 miles
  max_items_per_category: 10 # Max 10 items per category

categories:
  - name: "vehicles"
    enabled: true            # Enable vehicle search
    filters:
      min_price: 10000
      max_price: 25000
      min_year: 2018
```

## Step 5: Run the Agent

```bash
# Search all enabled categories
python main.py

# Search specific category
python main.py --category vehicles

# Enable debug logging
python main.py --log-level DEBUG
```

## Example Output

You'll see output like this:

```
================================================================================
Facebook Marketplace Agent
================================================================================
Searching categories: vehicles
LLM: openai (gpt-4)
Time window: Last 24 hours
Max distance: 30 miles
================================================================================

Fetching items for category: vehicles
Found 15 items

[1] ============================================================
2020 Toyota Camry - Excellent Condition
============================================================
Price: $22,500 USD
Distance: 8.3 miles

OVERALL SCORE: 8.7/10 ✓ RECOMMENDED

PROS:
  + Excellent price for year and condition
  + Low mileage (28,000 miles)
  + Complete service records
  + Very close to your location

CONS:
  - Minor scratch on rear bumper
```

## Common Issues

### "No module named 'langgraph'"
```bash
pip install -r requirements.txt
```

### "Facebook access token is required"
- Check that `.env` exists and has `FACEBOOK_ACCESS_TOKEN`
- Make sure you activated the virtual environment

### "No items found"
- Expand your search radius in `config.yaml`
- Adjust price ranges
- Try increasing `time_window_hours`

### API Errors
- Verify your Facebook token is valid
- Check you have the right permissions
- Facebook Marketplace API may have limited availability

## Next Steps

1. **Customize Categories**: Add more categories in `config.yaml`
2. **Adjust Scoring**: Change `recommendation_weights` to prioritize what matters to you
3. **Automate**: Set up a cron job to run the agent daily
4. **Extend**: Modify `src/agent_graph.py` to add custom evaluation logic

## Tips

- **Start Small**: Test with one category first
- **Check Logs**: Use `--log-level DEBUG` to troubleshoot
- **Save Results**: Recommendations are saved to `./recommendations/` by default
- **Iterate**: Adjust filters based on results

## Need Help?

- Check [README.md](README.md) for detailed documentation
- Review the code in `src/` to understand the workflow
- Facebook Graph API docs: https://developers.facebook.com/docs/graph-api

Happy hunting! 🎯
