"""LangGraph agent workflow for Facebook Marketplace recommendations."""

import os
import logging
from typing import Any, Dict, List
from datetime import datetime

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from geopy.distance import geodesic

from .models import (
    AgentState,
    MarketplaceItem,
    ItemLocation,
    SellerInfo,
    RecommendationScores,
    ItemRecommendation
)
from .facebook_client import FacebookMarketplaceClient
from .config import AgentConfig

logger = logging.getLogger(__name__)


class MarketplaceAgent:
    """LangGraph-based agent for Facebook Marketplace recommendations."""

    def __init__(self, config: AgentConfig):
        """Initialize the agent with configuration.

        Args:
            config: Agent configuration
        """
        self.config = config
        self.fb_client = FacebookMarketplaceClient()

        # Initialize LLM based on config
        if config.llm_provider == "openai":
            self.llm = ChatOpenAI(
                model=config.llm_model,
                api_key=os.getenv("OPENAI_API_KEY")
            )
        elif config.llm_provider == "anthropic":
            self.llm = ChatAnthropic(
                model=config.llm_model,
                api_key=os.getenv("ANTHROPIC_API_KEY")
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {config.llm_provider}")

        # Build the LangGraph workflow
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow.

        The workflow consists of these nodes:
        1. fetch_items: Retrieve items from Facebook Marketplace
        2. parse_items: Parse and structure the raw data
        3. filter_items: Apply filters and calculate distances
        4. evaluate_items: Use LLM to evaluate and score items
        5. rank_recommendations: Sort and filter final recommendations

        Returns:
            Compiled StateGraph
        """
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("fetch_items", self.fetch_items)
        workflow.add_node("parse_items", self.parse_items)
        workflow.add_node("filter_items", self.filter_items)
        workflow.add_node("evaluate_items", self.evaluate_items)
        workflow.add_node("rank_recommendations", self.rank_recommendations)

        # Define edges
        workflow.set_entry_point("fetch_items")
        workflow.add_edge("fetch_items", "parse_items")
        workflow.add_edge("parse_items", "filter_items")
        workflow.add_edge("filter_items", "evaluate_items")
        workflow.add_edge("evaluate_items", "rank_recommendations")
        workflow.add_edge("rank_recommendations", END)

        return workflow.compile()

    def fetch_items(self, state: AgentState) -> AgentState:
        """Fetch items from Facebook Marketplace API.

        Args:
            state: Current agent state

        Returns:
            Updated state with raw_items populated
        """
        logger.info(f"Fetching items for category: {state.category}")

        # Get category config
        category_config = next(
            (cat for cat in self.config.categories if cat.name == state.category),
            None
        )

        if not category_config:
            state.errors.append(f"Category not found: {state.category}")
            return state

        # Extract filters from category config
        filters = category_config.filters.model_dump(exclude_none=True)

        # Get home location for proximity search
        home_lat = float(os.getenv("HOME_LATITUDE", 0))
        home_lon = float(os.getenv("HOME_LONGITUDE", 0))

        # Search marketplace
        try:
            items = self.fb_client.search_marketplace(
                category=category_config.facebook_category_id,
                latitude=home_lat,
                longitude=home_lon,
                radius_miles=self.config.search_config.max_distance_miles,
                since_hours=self.config.search_config.time_window_hours,
                limit=self.config.search_config.max_items_per_category,
                **filters
            )
            state.raw_items = items
            logger.info(f"Fetched {len(items)} items")
        except Exception as e:
            logger.error(f"Error fetching items: {e}")
            state.errors.append(f"Error fetching items: {str(e)}")

        return state

    def parse_items(self, state: AgentState) -> AgentState:
        """Parse raw API responses into structured MarketplaceItem objects.

        Args:
            state: Current agent state

        Returns:
            Updated state with filtered_items populated
        """
        logger.info(f"Parsing {len(state.raw_items)} items")

        parsed_items = []
        for raw_item in state.raw_items:
            try:
                item = self._parse_single_item(raw_item, state.category)
                parsed_items.append(item)
            except Exception as e:
                logger.warning(f"Error parsing item {raw_item.get('id', 'unknown')}: {e}")
                state.errors.append(f"Parse error for item {raw_item.get('id', 'unknown')}: {str(e)}")

        state.filtered_items = parsed_items
        logger.info(f"Successfully parsed {len(parsed_items)} items")

        return state

    def _parse_single_item(self, raw_item: Dict[str, Any], category: str) -> MarketplaceItem:
        """Parse a single raw item into a MarketplaceItem.

        Args:
            raw_item: Raw item data from API
            category: Item category

        Returns:
            Parsed MarketplaceItem
        """
        # Extract location
        location_data = raw_item.get('location', {})
        location = ItemLocation(
            latitude=location_data.get('latitude', 0.0),
            longitude=location_data.get('longitude', 0.0),
            city=location_data.get('city'),
            state=location_data.get('state')
        )

        # Extract seller info
        seller_data = raw_item.get('from', {})
        seller = SellerInfo(
            seller_id=seller_data.get('id', 'unknown'),
            name=seller_data.get('name'),
            profile_url=seller_data.get('link')
        )

        # Parse created time
        created_time_str = raw_item.get('created_time', datetime.now().isoformat())
        try:
            created_time = datetime.fromisoformat(created_time_str.replace('Z', '+00:00'))
        except:
            created_time = datetime.now()

        # Extract category-specific attributes
        category_attrs = {}
        if category == 'vehicles':
            category_attrs = {
                'mileage': raw_item.get('vehicle_mileage'),
                'year': raw_item.get('vehicle_year'),
                'make': raw_item.get('vehicle_make'),
                'model': raw_item.get('vehicle_model'),
                'condition': raw_item.get('condition')
            }
        elif category == 'rental_properties':
            category_attrs = {
                'square_feet': raw_item.get('square_feet'),
                'bedrooms': raw_item.get('bedrooms'),
                'bathrooms': raw_item.get('bathrooms'),
                'property_type': raw_item.get('property_type')
            }

        # Build MarketplaceItem
        return MarketplaceItem(
            item_id=raw_item.get('id', 'unknown'),
            title=raw_item.get('name', raw_item.get('marketplace_listing_title', '')),
            description=raw_item.get('description', ''),
            price=float(raw_item.get('price', 0)),
            currency=raw_item.get('currency', 'USD'),
            category=category,
            posted_date=created_time,
            location=location,
            seller=seller,
            images=raw_item.get('images', []),
            url=raw_item.get('url', ''),
            category_attributes=category_attrs,
            raw_data=raw_item
        )

    def filter_items(self, state: AgentState) -> AgentState:
        """Apply additional filtering and calculate distances.

        Args:
            state: Current agent state

        Returns:
            Updated state with distance calculations
        """
        logger.info(f"Filtering {len(state.filtered_items)} items")

        home_lat = float(os.getenv("HOME_LATITUDE", 0))
        home_lon = float(os.getenv("HOME_LONGITUDE", 0))
        home_location = (home_lat, home_lon)

        filtered_items = []
        for item in state.filtered_items:
            # Calculate distance from home
            item_location = (item.location.latitude, item.location.longitude)
            distance = geodesic(home_location, item_location).miles
            item.location.distance_from_home = distance

            # Apply distance filter
            if distance <= self.config.search_config.max_distance_miles:
                filtered_items.append(item)

        state.filtered_items = filtered_items
        logger.info(f"{len(filtered_items)} items after filtering")

        return state

    def evaluate_items(self, state: AgentState) -> AgentState:
        """Use LLM to evaluate and score items.

        Args:
            state: Current agent state

        Returns:
            Updated state with recommendations
        """
        logger.info(f"Evaluating {len(state.filtered_items)} items with LLM")

        recommendations = []
        for item in state.filtered_items:
            try:
                recommendation = self._evaluate_single_item(item, state.category)
                recommendations.append(recommendation)
            except Exception as e:
                logger.error(f"Error evaluating item {item.item_id}: {e}")
                state.errors.append(f"Evaluation error for item {item.item_id}: {str(e)}")

        state.recommendations = recommendations
        logger.info(f"Generated {len(recommendations)} recommendations")

        return state

    def _evaluate_single_item(self, item: MarketplaceItem, category: str) -> ItemRecommendation:
        """Evaluate a single item using the LLM.

        Args:
            item: Marketplace item to evaluate
            category: Item category

        Returns:
            ItemRecommendation with scores and reasoning
        """
        # Get category config for evaluation params
        category_config = next(
            (cat for cat in self.config.categories if cat.name == category),
            None
        )

        evaluation_params = category_config.evaluation_params if category_config else []

        # Build prompt for LLM
        system_prompt = f"""You are an expert marketplace item evaluator.
You will analyze items and provide scores on a scale of 0-10 for the following criteria:

1. **Price Score** (0-10): How good is the value? Consider market rates and condition.
2. **Quality Score** (0-10): Based on description, condition, and category-specific attributes.
3. **Distance Score** (0-10): Based on proximity (closer is better).
4. **Seller Reliability** (0-10): Based on available seller information.

Provide objective, data-driven assessments."""

        item_prompt = f"""Evaluate this {category} listing:

**Title**: {item.title}
**Price**: ${item.price} {item.currency}
**Description**: {item.description}
**Distance from home**: {item.location.distance_from_home:.1f} miles
**Posted**: {item.posted_date.strftime('%Y-%m-%d %H:%M')}
**Location**: {item.location.city}, {item.location.state}

**Category-specific attributes**:
{self._format_attributes(item.category_attributes, evaluation_params)}

**Seller**: {item.seller.name or 'Unknown'} (ID: {item.seller.seller_id})

Provide:
1. Scores for each criterion (0-10)
2. Overall reasoning
3. List of pros (2-4 points)
4. List of cons (2-4 points)
5. Final recommendation (yes/no)

Format your response as:
PRICE_SCORE: [score]
QUALITY_SCORE: [score]
DISTANCE_SCORE: [score]
SELLER_SCORE: [score]
REASONING: [your reasoning]
PROS: [bullet points]
CONS: [bullet points]
RECOMMENDED: [YES/NO]
"""

        # Get LLM response
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=item_prompt)
        ]

        response = self.llm.invoke(messages)
        response_text = response.content

        # Parse LLM response
        scores, reasoning, pros, cons, recommended = self._parse_llm_response(response_text)

        # Calculate weighted overall score
        weights = {
            'price_score': self.config.recommendation_weights.price_score,
            'quality_score': self.config.recommendation_weights.quality_score,
            'distance_score': self.config.recommendation_weights.distance_score,
            'seller_reliability': self.config.recommendation_weights.seller_reliability
        }

        overall_score = scores.calculate_weighted_score(weights)

        return ItemRecommendation(
            item=item,
            scores=scores,
            overall_score=overall_score,
            reasoning=reasoning,
            pros=pros,
            cons=cons,
            recommended=recommended and overall_score >= self.config.min_recommendation_score
        )

    def _format_attributes(self, attributes: Dict[str, Any], evaluation_params: List[str]) -> str:
        """Format category attributes for display.

        Args:
            attributes: Category-specific attributes
            evaluation_params: List of important parameters to highlight

        Returns:
            Formatted string
        """
        lines = []
        for key, value in attributes.items():
            if value is not None:
                highlight = "**" if key in evaluation_params else ""
                lines.append(f"{highlight}{key}{highlight}: {value}")
        return "\n".join(lines) if lines else "No additional attributes"

    def _parse_llm_response(self, response_text: str) -> tuple:
        """Parse the LLM's structured response.

        Args:
            response_text: Raw LLM response

        Returns:
            Tuple of (scores, reasoning, pros, cons, recommended)
        """
        lines = response_text.strip().split('\n')

        # Default values
        price_score = 5.0
        quality_score = 5.0
        distance_score = 5.0
        seller_score = 5.0
        reasoning = ""
        pros = []
        cons = []
        recommended = False

        # Parse response
        current_section = None
        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith('PRICE_SCORE:'):
                price_score = self._extract_score(line)
            elif line.startswith('QUALITY_SCORE:'):
                quality_score = self._extract_score(line)
            elif line.startswith('DISTANCE_SCORE:'):
                distance_score = self._extract_score(line)
            elif line.startswith('SELLER_SCORE:'):
                seller_score = self._extract_score(line)
            elif line.startswith('REASONING:'):
                reasoning = line.replace('REASONING:', '').strip()
                current_section = 'reasoning'
            elif line.startswith('PROS:'):
                current_section = 'pros'
            elif line.startswith('CONS:'):
                current_section = 'cons'
            elif line.startswith('RECOMMENDED:'):
                recommended = 'YES' in line.upper()
            elif current_section == 'reasoning' and not any(line.startswith(x) for x in ['PRICE_', 'QUALITY_', 'DISTANCE_', 'SELLER_', 'PROS:', 'CONS:', 'RECOMMENDED:']):
                reasoning += " " + line
            elif current_section == 'pros' and line.startswith(('-', '•', '*')):
                pros.append(line.lstrip('-•* '))
            elif current_section == 'cons' and line.startswith(('-', '•', '*')):
                cons.append(line.lstrip('-•* '))

        scores = RecommendationScores(
            price_score=price_score,
            quality_score=quality_score,
            distance_score=distance_score,
            seller_reliability=seller_score
        )

        return scores, reasoning.strip(), pros, cons, recommended

    def _extract_score(self, line: str) -> float:
        """Extract numeric score from a line.

        Args:
            line: Line containing score

        Returns:
            Score as float (0-10)
        """
        import re
        match = re.search(r'(\d+(?:\.\d+)?)', line)
        if match:
            score = float(match.group(1))
            return min(max(score, 0), 10)  # Clamp to 0-10
        return 5.0  # Default

    def rank_recommendations(self, state: AgentState) -> AgentState:
        """Sort and filter final recommendations.

        Args:
            state: Current agent state

        Returns:
            Updated state with sorted recommendations
        """
        logger.info("Ranking recommendations")

        # Sort by overall score (descending)
        state.recommendations.sort(key=lambda x: x.overall_score, reverse=True)

        # Filter by minimum score
        state.recommendations = [
            rec for rec in state.recommendations
            if rec.overall_score >= self.config.min_recommendation_score
        ]

        logger.info(f"Final recommendations: {len(state.recommendations)}")

        return state

    def run(self, category: str) -> List[ItemRecommendation]:
        """Run the agent for a specific category.

        Args:
            category: Category to search

        Returns:
            List of recommendations
        """
        logger.info(f"Starting agent run for category: {category}")
        start_time = datetime.now()

        initial_state = AgentState(category=category)

        # Run the graph
        final_state = self.graph.invoke(initial_state)

        processing_time = (datetime.now() - start_time).total_seconds()
        final_state.processing_time = processing_time

        logger.info(f"Agent run completed in {processing_time:.2f}s")

        if final_state.errors:
            logger.warning(f"Errors during processing: {final_state.errors}")

        return final_state.recommendations
