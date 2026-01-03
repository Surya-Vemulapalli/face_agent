# Facebook Marketplace Agent - Project Summary

## What This Project Does

This is an **autonomous AI agent** built with LangGraph that searches Facebook Marketplace and provides intelligent recommendations for items you're interested in. Think of it as your personal shopping assistant that:

- 🔍 Searches Facebook Marketplace automatically
- 🤖 Uses AI (GPT-4 or Claude) to evaluate items
- 📊 Scores items based on price, quality, distance, and seller reliability
- 📝 Provides detailed reasoning for each recommendation
- ⚙️ Supports multiple categories with category-specific parameters

## Key Features

### 1. Agentic Architecture (LangGraph)
Built using LangGraph, an agentic AI framework that creates autonomous multi-step workflows. The agent doesn't just execute one task - it orchestrates an entire pipeline:

- Fetches data from APIs
- Parses and structures information
- Applies intelligent filtering
- Evaluates with AI reasoning
- Ranks and presents results

### 2. Category-Specific Intelligence
Different items need different evaluation criteria:

- **Vehicles**: Considers mileage, year, make, model, condition
- **Rental Properties**: Evaluates square footage, bedrooms, bathrooms, amenities
- **Electronics**: Checks brand, condition, warranty, age

Each category can have custom filters and evaluation parameters.

### 3. Multi-Criteria Scoring
Every item is scored on 4 dimensions (0-10 scale):

1. **Price Score**: How good is the deal?
2. **Quality Score**: Condition and attributes
3. **Distance Score**: How close to you?
4. **Seller Reliability**: How trustworthy is the seller?

You control the weight of each criterion in the final score.

### 4. LLM-Powered Evaluation
Uses large language models (OpenAI GPT-4 or Anthropic Claude) to:

- Analyze item descriptions
- Identify red flags
- Provide reasoning for scores
- Generate pros/cons lists
- Make recommendation decisions

### 5. Highly Configurable
Everything is configurable via YAML:

- Search parameters (time window, distance, limits)
- Category filters (price ranges, specific attributes)
- Scoring weights (prioritize what matters to you)
- LLM provider and model
- Output format and location

## Project Structure

```
Project_02Jan2026/
├── main.py                    # Application entry point
├── config.yaml                # Main configuration file
├── .env                       # API keys and secrets (create from .env.example)
├── requirements.txt           # Python dependencies
│
├── src/                       # Core source code
│   ├── agent_graph.py         # LangGraph workflow implementation
│   ├── facebook_client.py     # Facebook Graph API client
│   ├── models.py              # Pydantic data models
│   ├── config.py              # Configuration management
│   └── utils.py               # Utility functions
│
├── examples/                  # Example extensions
│   └── custom_evaluator.py    # How to create custom evaluation logic
│
├── docs/                      # Documentation
│   ├── README.md              # Main documentation
│   ├── QUICKSTART.md          # Quick setup guide
│   ├── ARCHITECTURE.md        # Technical architecture
│   └── PROJECT_SUMMARY.md     # This file
│
└── recommendations/           # Output directory (created at runtime)
    └── vehicles_20260102_093045.json
```

## Technology Stack

### Core Framework
- **LangGraph**: Agentic workflow orchestration
- **LangChain**: LLM abstraction and integration

### AI Models
- **OpenAI GPT-4**: Advanced reasoning and evaluation
- **Anthropic Claude**: Alternative LLM provider

### Data & APIs
- **Facebook Graph API**: Marketplace data source
- **Pydantic**: Data validation and typing
- **Geopy**: Distance calculations

### Utilities
- **python-dotenv**: Environment management
- **PyYAML**: Configuration parsing
- **Tenacity**: Retry logic
- **Requests**: HTTP client

## Use Cases

### 1. Vehicle Shopping
```yaml
Search for vehicles with:
- Price range: $10k-$30k
- Year: 2018 or newer
- Max mileage: 80k
- Within 30 miles

Agent evaluates:
- Market value comparison
- Mileage vs. year ratio
- Seller reputation
- Distance from home
```

### 2. Apartment Hunting
```yaml
Search for rentals with:
- Price: $1,500-$3,000/month
- Min 2 bedrooms
- Min 800 sq ft
- Within 20 miles

Agent evaluates:
- Price per square foot
- Amenities value
- Location convenience
- Landlord reliability
```

### 3. Electronics Deals
```yaml
Search for electronics with:
- Price range: $100-$2,000
- Specific brands
- Good condition only

Agent evaluates:
- Price vs. retail value
- Condition assessment
- Warranty availability
- Seller trustworthiness
```

## How It Works

### The Workflow

1. **You configure** what you're looking for in `config.yaml`
   - Set your preferences, filters, and priorities

2. **Agent fetches** items from Facebook Marketplace
   - Only items posted in last 24 hours (configurable)
   - Within your specified distance and price range

3. **Agent parses** the raw data
   - Structures information into typed models
   - Extracts category-specific attributes

4. **Agent filters** results
   - Calculates exact distance from your home
   - Removes items that don't meet criteria

5. **AI evaluates** each item
   - LLM analyzes description and attributes
   - Scores on multiple criteria
   - Provides reasoning and pros/cons

6. **Agent ranks** recommendations
   - Calculates weighted overall scores
   - Sorts by score
   - Filters out low-scoring items

7. **You receive** the results
   - Console output with detailed summaries
   - JSON files saved for later reference
   - Clear recommendations with reasoning

### Example Output

```
================================================================================
[1] 2020 Toyota Camry - Excellent Condition
================================================================================
Price: $22,500 USD
Distance: 8.3 miles
Posted: 2026-01-02 08:30
Location: San Francisco, CA

OVERALL SCORE: 8.7/10 ✓ RECOMMENDED

DETAILED SCORES:
  - Price Value:      8.5/10
  - Quality:          8.0/10
  - Distance:         9.0/10
  - Seller Reliability: 7.5/10

REASONING:
Excellent value for a 2020 Camry with only 28,000 miles. Price is approximately
$2,000 below average market value for this year and mileage. Vehicle appears
well-maintained based on description. Seller has positive response history.

PROS:
  + Priced $2,000 below market value
  + Very low mileage (28,000 miles for 2020)
  + Complete service records included
  + Single owner vehicle
  + Close to your location

CONS:
  - Minor cosmetic scratch on rear bumper
  - Seller has limited transaction history
```

## Customization & Extension

### Easy Customizations

1. **Adjust scoring weights** - Prioritize what matters to you
2. **Add new categories** - Search for furniture, appliances, etc.
3. **Change filters** - Modify price ranges, distances, time windows
4. **Switch LLM provider** - Use OpenAI or Anthropic

### Advanced Extensions

1. **Custom Evaluators** - Add domain expertise (see [examples/custom_evaluator.py](examples/custom_evaluator.py))
2. **New Graph Nodes** - Add price comparison, image analysis, etc.
3. **Multi-Platform** - Extend to search Craigslist, OfferUp, eBay
4. **Notifications** - Add email/SMS alerts for great deals
5. **Price Tracking** - Monitor items over time
6. **Machine Learning** - Learn from your preferences

## Setup Time

- **Basic Setup**: 5-10 minutes
  - Install dependencies
  - Configure .env file
  - Adjust config.yaml

- **First Run**: 30-60 seconds
  - Depends on number of items found
  - LLM evaluation takes most time

- **Ongoing Use**: Just run `python main.py`

## Requirements

### Technical Requirements
- Python 3.9+
- Facebook Graph API access token
- OpenAI API key OR Anthropic API key
- Your home coordinates (latitude/longitude)

### Cost Considerations
- **Facebook API**: Free tier available (rate limits apply)
- **LLM API**: Pay per token
  - GPT-4: ~$0.03-$0.06 per item evaluation
  - Claude: ~$0.015-$0.075 per item evaluation
- Estimated: $0.50-$3.00 per run (20-50 items)

## Why LangGraph?

This project demonstrates LangGraph's strengths:

1. **Clear State Management**: State flows cleanly through the pipeline
2. **Node Modularity**: Each step is isolated and testable
3. **Error Resilience**: Individual failures don't crash the workflow
4. **Extensibility**: Easy to add new nodes or modify the graph
5. **Observability**: Clear visibility into each step's execution

## Real-World Applications

This same pattern can be applied to:

- 🏠 Real estate searching
- 💼 Job posting analysis
- 📰 News aggregation and summarization
- 🛒 Price comparison across platforms
- 📊 Market research and competitor analysis
- 🎯 Lead generation and qualification

## Next Steps

1. **Setup**: Follow [QUICKSTART.md](QUICKSTART.md)
2. **Run**: Execute `python main.py`
3. **Review**: Check the recommendations
4. **Customize**: Adjust `config.yaml` to your preferences
5. **Extend**: Add custom logic using [examples/custom_evaluator.py](examples/custom_evaluator.py) as a template

## Learn More

- **Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- **Documentation**: Read [README.md](README.md) for comprehensive docs
- **Examples**: Check `examples/` directory for customization patterns

## Project Status

✅ **Complete and Functional**

All core features implemented:
- ✅ LangGraph workflow
- ✅ Facebook API integration
- ✅ Multi-category support
- ✅ LLM evaluation
- ✅ Scoring system
- ✅ Configuration management
- ✅ Error handling
- ✅ Documentation
- ✅ Examples

Ready for use and extension!

---

**Created**: January 2026
**Framework**: LangGraph + LangChain
**Language**: Python 3.9+
**License**: MIT
