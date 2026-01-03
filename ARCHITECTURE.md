# Architecture Documentation

## Overview

The Facebook Marketplace Agent is built using **LangGraph**, an agentic AI framework that enables multi-step autonomous workflows. The system follows a directed graph pattern where each node performs a specific task in the recommendation pipeline.

## Core Components

### 1. LangGraph Workflow

The agent implements a linear workflow with 5 main nodes:

```
START
  ↓
┌─────────────────┐
│  fetch_items    │  Retrieve items from Facebook API
└────────┬────────┘
         ↓
┌─────────────────┐
│  parse_items    │  Structure raw data into typed models
└────────┬────────┘
         ↓
┌─────────────────┐
│  filter_items   │  Apply filters & calculate distances
└────────┬────────┘
         ↓
┌─────────────────┐
│ evaluate_items  │  LLM scoring & reasoning
└────────┬────────┘
         ↓
┌─────────────────┐
│rank_recommendations│ Sort & filter results
└────────┬────────┘
         ↓
        END
```

### 2. State Management

The `AgentState` model tracks data through the workflow:

```python
class AgentState:
    category: str                           # Input: Category to search
    search_params: Dict                     # Input: Search parameters
    raw_items: List[Dict]                   # After fetch_items
    filtered_items: List[MarketplaceItem]   # After parse_items & filter_items
    recommendations: List[ItemRecommendation]  # After evaluate_items
    errors: List[str]                       # Error tracking
    processing_time: float                  # Metadata
```

State flows through each node, being enriched at each step.

### 3. Data Models

The system uses strongly-typed Pydantic models:

- **MarketplaceItem**: Represents a marketplace listing
  - Includes location, seller info, category-specific attributes
  - Stores raw API data for debugging

- **ItemRecommendation**: Complete recommendation with scores
  - Individual scores (price, quality, distance, seller)
  - Weighted overall score
  - LLM reasoning and pros/cons

- **RecommendationScores**: Individual criterion scores (0-10)

## Workflow Details

### Node 1: fetch_items

**Purpose**: Retrieve items from Facebook Marketplace API

**Process**:
1. Load category configuration
2. Extract filters (price, category-specific)
3. Get user's home location
4. Call Facebook Graph API with parameters
5. Store raw responses in `state.raw_items`

**Error Handling**:
- Retry logic with exponential backoff (3 attempts)
- Errors logged, execution continues

### Node 2: parse_items

**Purpose**: Convert raw API data to structured models

**Process**:
1. Iterate through `raw_items`
2. Extract standard fields (title, price, description)
3. Parse location and seller data
4. Extract category-specific attributes:
   - Vehicles: mileage, year, make, model
   - Rentals: square_feet, bedrooms, bathrooms
5. Create `MarketplaceItem` objects
6. Store in `state.filtered_items`

**Error Handling**:
- Individual parsing errors don't stop processing
- Malformed items logged and skipped

### Node 3: filter_items

**Purpose**: Apply additional filtering and enrich with calculated data

**Process**:
1. Calculate distance from home for each item using geodesic distance
2. Filter out items beyond max_distance
3. Update item location with distance info

**Formula**: Uses geopy's geodesic distance calculation (accounts for Earth's curvature)

### Node 4: evaluate_items

**Purpose**: Use LLM to score and evaluate each item

**Process**:
1. For each item, construct evaluation prompt with:
   - Item details
   - Category-specific attributes
   - Distance from home
   - Seller information
2. Send to LLM (OpenAI or Anthropic)
3. Parse structured response:
   - Individual scores (0-10) for each criterion
   - Reasoning text
   - Pros and cons lists
   - Recommendation yes/no
4. Calculate weighted overall score
5. Create `ItemRecommendation` objects

**LLM Prompt Structure**:
- System prompt: Expert evaluator persona
- User prompt: Structured item data + evaluation instructions
- Expected format: Structured text with labeled sections

**Scoring**:
```python
overall_score = (
    price_score * weight_price +
    quality_score * weight_quality +
    distance_score * weight_distance +
    seller_score * weight_seller
)
```

### Node 5: rank_recommendations

**Purpose**: Sort and filter final results

**Process**:
1. Sort recommendations by overall_score (descending)
2. Filter out items below `min_recommendation_score`
3. Return final list

## Configuration System

### Three-Level Configuration

1. **Environment Variables** (.env)
   - API keys
   - Secrets
   - User location

2. **YAML Configuration** (config.yaml)
   - LLM settings
   - Search parameters
   - Category definitions
   - Scoring weights

3. **Runtime Parameters** (CLI arguments)
   - Override category
   - Logging level
   - Output options

### Configuration Loading

```python
# Load order:
1. Parse YAML → Pydantic model validation
2. Load .env → Environment variables
3. Parse CLI args → Runtime overrides
4. Initialize agent with merged config
```

## Extensibility Points

### 1. Custom Evaluators

Override `_evaluate_single_item()` to implement custom logic:

```python
class CustomAgent(MarketplaceAgent):
    def _evaluate_single_item(self, item, category):
        if category == "vehicles":
            return self.custom_vehicle_eval(item)
        return super()._evaluate_single_item(item, category)
```

See [examples/custom_evaluator.py](examples/custom_evaluator.py)

### 2. Additional Graph Nodes

Add nodes to the workflow:

```python
workflow.add_node("price_comparison", self.compare_prices)
workflow.add_edge("filter_items", "price_comparison")
workflow.add_edge("price_comparison", "evaluate_items")
```

### 3. New Categories

1. Add category config in YAML
2. Update `CategoryFilter` with new filter fields
3. Update `_parse_single_item()` to extract category attributes
4. Optionally add custom evaluation logic

### 4. Alternative Data Sources

Replace `FacebookMarketplaceClient` with other marketplace APIs:
- Craigslist
- OfferUp
- eBay
- Local classifieds

Just implement the same interface:
```python
def search_marketplace(category, filters, ...) -> List[Dict]
```

## Error Handling Strategy

### Levels of Error Handling

1. **API Level** (facebook_client.py)
   - Retry with exponential backoff
   - Log errors, return empty list
   - Don't crash the agent

2. **Node Level** (agent_graph.py)
   - Try/except around individual items
   - Add to `state.errors`
   - Continue processing remaining items

3. **Application Level** (main.py)
   - Catch initialization errors
   - Display helpful error messages
   - Graceful degradation

### Error Recovery

- Individual item failures don't stop the workflow
- Category failures are isolated
- Partial results are still useful

## Performance Considerations

### Optimization Strategies

1. **Parallel Processing**: Can process multiple categories in parallel by running separate agent instances

2. **Caching**: Facebook client could cache results for a short period

3. **Batch LLM Calls**: Could batch multiple items in one LLM call to reduce API overhead

4. **Async I/O**: Graph nodes could be made async for better I/O performance

### Current Bottlenecks

- LLM evaluation is sequential (one item at a time)
- Each category is processed separately
- Facebook API rate limits

### Scaling Recommendations

For high-volume usage:
```python
# Use cheaper/faster model for initial filtering
# Use better model for final ranking
```

## Security Considerations

### API Keys

- Never commit `.env` file
- Use environment variables only
- Rotate tokens regularly

### Input Validation

- Pydantic validates all configuration
- Price ranges validated
- Coordinates validated

### Data Privacy

- User location stored only in .env
- No PII logged
- Recommendations saved locally

## Testing Strategy

### Unit Tests
- Test individual node functions
- Mock Facebook API responses
- Validate score calculations

### Integration Tests
- Test full workflow with mock data
- Validate state transitions
- Check error handling paths

### End-to-End Tests
- Requires valid API credentials
- Test with real (limited) data
- Validate output format

## Future Enhancements

### Potential Improvements

1. **Comparative Analysis**: Compare similar items before scoring

2. **Historical Tracking**: Track price changes over time

3. **Notifications**: Alert when good deals appear

4. **Multi-platform**: Search multiple marketplaces simultaneously

5. **Machine Learning**: Learn from user feedback to improve recommendations

6. **Image Analysis**: Use vision models to assess item condition from photos

7. **Price Prediction**: Predict future price trends

8. **Negotiation Assistant**: Suggest optimal offer prices

## Dependencies Graph

```
main.py
  ├─> agent_graph.py
  │     ├─> facebook_client.py
  │     ├─> models.py
  │     └─> config.py
  ├─> utils.py
  └─> config.py

External Dependencies:
  ├─> langgraph (workflow)
  ├─> langchain (LLM interface)
  ├─> pydantic (validation)
  ├─> geopy (distance calculation)
  └─> requests (HTTP client)
```

## Deployment Options

### 1. Manual Execution
```bash
python main.py
```

### 2. Scheduled (Cron)
```bash
# Run daily at 9 AM
0 9 * * * cd /path/to/agent && python main.py
```

### 3. Web Service
Wrap in FastAPI for HTTP endpoint access

### 4. Container
```dockerfile
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "main.py"]
```

## Monitoring

### Metrics to Track

- Items fetched per category
- Parsing success rate
- Average LLM response time
- Recommendations per run
- Error rates

### Logging Levels

- **DEBUG**: Full state dumps, API responses
- **INFO**: High-level progress, results summary
- **WARNING**: Parsing failures, individual errors
- **ERROR**: Node failures, API errors

## Conclusion

This architecture provides a flexible, extensible foundation for building marketplace recommendation agents. The LangGraph workflow ensures clear separation of concerns, while the typed models and configuration system make it easy to customize and extend.
