# Facebook Marketplace Agent

An intelligent agentic AI system built with LangGraph that automatically searches Facebook Marketplace, retrieves items of interest, and provides LLM-powered recommendations based on price, quality, distance, and seller reliability.

## Features

- **Agentic Workflow**: Built using LangGraph for multi-step autonomous processing
- **Multi-Category Support**: Search vehicles, rental properties, electronics, and more
- **Smart Filtering**: Category-specific parameters (mileage for vehicles, square feet for rentals)
- **LLM-Powered Recommendations**: Uses OpenAI or Anthropic models to evaluate items
- **Configurable Scoring**: Weighted scoring system for price, quality, distance, and seller reliability
- **Distance Calculation**: Automatically calculates distance from your home location
- **Flexible Configuration**: YAML-based configuration for easy customization

## Architecture

The agent uses a LangGraph workflow with the following nodes:

1. **fetch_items**: Retrieves items from Facebook Marketplace Graph API
2. **parse_items**: Structures raw API data into typed models
3. **filter_items**: Applies filters and calculates distances
4. **evaluate_items**: Uses LLM to score and evaluate each item
5. **rank_recommendations**: Sorts and filters final recommendations

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│ Fetch Items │ --> │ Parse Items │ --> │ Filter Items │
└─────────────┘     └─────────────┘     └──────────────┘
                                               │
                                               v
┌─────────────────┐     ┌──────────────────┐
│ Rank & Filter   │ <-- │ Evaluate w/ LLM  │
└─────────────────┘     └──────────────────┘
```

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

Edit `.env` and add your API keys:
- `FACEBOOK_ACCESS_TOKEN`: Your Facebook Graph API access token
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`: LLM provider API key
- `HOME_LATITUDE` and `HOME_LONGITUDE`: Your home coordinates for distance calculation

## Configuration

The agent is configured via `config.yaml`. Key sections:

### LLM Configuration
```yaml
llm_provider: "openai"  # or "anthropic"
llm_model: "gpt-4"      # or "claude-3-opus-20240229"
```

### Search Configuration
```yaml
search_config:
  time_window_hours: 24        # Search items from last 24 hours
  max_distance_miles: 50       # Maximum distance from home
  max_items_per_category: 20   # Limit items per search
```

### Categories
Each category can have specific filters and evaluation parameters:

```yaml
categories:
  - name: "vehicles"
    enabled: true
    facebook_category_id: "vehicles"
    filters:
      min_price: 5000
      max_price: 30000
      min_year: 2015
      max_mileage: 80000
    evaluation_params:
      - "mileage"
      - "year"
      - "condition"
```

### Recommendation Weights
Customize how items are scored:

```yaml
recommendation_weights:
  price_score: 0.30        # 30% weight on price value
  quality_score: 0.25      # 25% weight on quality
  distance_score: 0.20     # 20% weight on proximity
  seller_reliability: 0.25 # 25% weight on seller
```

## Usage

### Run for all enabled categories:
```bash
python main.py
```

### Run for a specific category:
```bash
python main.py --category vehicles
```

### Customize configuration file:
```bash
python main.py --config custom_config.yaml
```

### Enable debug logging:
```bash
python main.py --log-level DEBUG
```

### Save logs to file:
```bash
python main.py --log-file agent.log
```

### Don't save recommendations to file:
```bash
python main.py --no-save
```

## Output

The agent produces:

1. **Console Output**: Formatted recommendations with scores and reasoning
2. **JSON Files**: Saved to `./recommendations/` (configurable) with full details
3. **Logs**: Detailed execution logs

### Example Recommendation Output:

```
================================================================================
2019 Honda Civic - Low Mileage
================================================================================
Price: $18,500 USD
Distance: 12.3 miles
Posted: 2026-01-02 08:30
Location: San Francisco, CA
URL: https://facebook.com/marketplace/item/...

OVERALL SCORE: 8.2/10 ✓ RECOMMENDED

DETAILED SCORES:
  - Price Value:      8.5/10
  - Quality:          8.0/10
  - Distance:         9.0/10
  - Seller Reliability: 7.5/10

REASONING:
Excellent value for a 2019 Honda Civic with only 35,000 miles. Price is below
market average for this year and mileage. Well-maintained based on description.

PROS:
  + Below market price by approximately $2,000
  + Low mileage for year (35,000 miles)
  + Single owner with complete service records
  + Located nearby (12.3 miles)

CONS:
  - Minor cosmetic wear on driver's seat
  - Seller has limited response history
```

## Facebook Graph API Setup

To use this agent, you need a Facebook Graph API access token:

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create an app or use an existing one
3. Generate a user access token with `marketplace_api` permissions
4. Add the token to your `.env` file

**Note**: The Facebook Marketplace API has limited availability and may require special access. This implementation provides the framework, but you may need to adjust the API endpoints based on your access level.

## Extending the Agent

### Adding New Categories

1. Add category configuration in `config.yaml`:
```yaml
categories:
  - name: "furniture"
    enabled: true
    facebook_category_id: "furniture"
    filters:
      min_price: 50
      max_price: 1000
    evaluation_params:
      - "condition"
      - "brand"
      - "dimensions"
```

2. Update `CategoryFilter` in `src/config.py` if needed for new filter types

3. Update `_parse_single_item()` in `src/agent_graph.py` to extract category-specific attributes

### Customizing LLM Evaluation

Modify the `_evaluate_single_item()` method in `src/agent_graph.py` to:
- Change the prompt structure
- Add new scoring criteria
- Adjust evaluation logic

### Adding Notifications

Implement notification handlers in a new module and hook them into the output configuration.

## Project Structure

```
.
├── main.py                 # Entry point
├── config.yaml             # Configuration file
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration models
│   ├── models.py          # Data models
│   ├── facebook_client.py # Facebook API client
│   ├── agent_graph.py     # LangGraph workflow
│   └── utils.py           # Utility functions
└── recommendations/        # Output directory
```

## Troubleshooting

### "Facebook access token is required"
- Ensure `FACEBOOK_ACCESS_TOKEN` is set in your `.env` file
- Verify the token is valid and has correct permissions

### "Error initializing agent"
- Check that your LLM API key is correctly set in `.env`
- Verify you're using the correct provider name (`openai` or `anthropic`)

### "No items found"
- Try expanding your search radius
- Adjust price filters in `config.yaml`
- Increase `time_window_hours`
- Check that the category is enabled

### API Rate Limits
The Facebook client includes automatic retry logic with exponential backoff. If you hit rate limits, the agent will wait and retry.

## Contributing

This is a framework for building marketplace recommendation agents. Feel free to:
- Add support for other marketplace platforms
- Implement additional scoring algorithms
- Enhance the LLM prompts
- Add visualization features

## License

MIT License - feel free to use and modify for your needs.

## Disclaimer

This tool is for personal use. Ensure you comply with Facebook's Terms of Service and API usage policies. The actual Facebook Marketplace API endpoints and permissions may vary from this implementation.
