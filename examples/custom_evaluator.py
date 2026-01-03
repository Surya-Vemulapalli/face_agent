"""Example: Creating a custom evaluator for specific use cases.

This example shows how to extend the agent with custom evaluation logic
for specific categories or criteria.
"""

from typing import Dict, Any
from src.models import MarketplaceItem, RecommendationScores, ItemRecommendation
from src.agent_graph import MarketplaceAgent
from src.config import AgentConfig


class VehicleExpert:
    """Custom evaluator for vehicles with domain expertise."""

    # Market value data (simplified - in real use, integrate with Kelly Blue Book API)
    MARKET_VALUES = {
        "honda civic": {"2019": 18500, "2020": 20000, "2021": 22000},
        "toyota camry": {"2019": 20000, "2020": 22000, "2021": 24000},
        "ford f150": {"2019": 28000, "2020": 32000, "2021": 36000}
    }

    @staticmethod
    def evaluate_vehicle_price(item: MarketplaceItem) -> float:
        """Evaluate vehicle price against market value.

        Returns:
            Score from 0-10, where 10 means significantly under market value
        """
        # Extract vehicle info
        make_model = f"{item.category_attributes.get('make', '')} {item.category_attributes.get('model', '')}".lower()
        year = str(item.category_attributes.get('year', ''))

        # Get market value
        market_value = None
        for vehicle, years in VehicleExpert.MARKET_VALUES.items():
            if vehicle in make_model:
                market_value = years.get(year)
                break

        if not market_value:
            return 5.0  # Unknown - neutral score

        # Calculate price difference
        price_diff_pct = ((market_value - item.price) / market_value) * 100

        # Score based on price difference
        if price_diff_pct > 20:  # 20%+ under market
            return 10.0
        elif price_diff_pct > 15:
            return 9.0
        elif price_diff_pct > 10:
            return 8.0
        elif price_diff_pct > 5:
            return 7.0
        elif price_diff_pct > 0:
            return 6.0
        elif price_diff_pct > -5:  # At market value
            return 5.0
        elif price_diff_pct > -10:
            return 4.0
        else:  # Significantly over market
            return 3.0

    @staticmethod
    def evaluate_vehicle_mileage(item: MarketplaceItem) -> float:
        """Evaluate vehicle based on mileage.

        Returns:
            Score from 0-10, where 10 means very low mileage for year
        """
        year = item.category_attributes.get('year')
        mileage = item.category_attributes.get('mileage')

        if not year or not mileage:
            return 5.0

        # Assume average 12,000 miles per year
        current_year = 2026
        expected_mileage = (current_year - year) * 12000

        # Score based on mileage vs expected
        ratio = mileage / expected_mileage if expected_mileage > 0 else 1.0

        if ratio < 0.5:  # Half of expected
            return 10.0
        elif ratio < 0.7:
            return 9.0
        elif ratio < 0.9:
            return 8.0
        elif ratio < 1.1:  # Around expected
            return 7.0
        elif ratio < 1.3:
            return 6.0
        elif ratio < 1.5:
            return 5.0
        else:
            return 3.0

    @staticmethod
    def check_red_flags(item: MarketplaceItem) -> tuple[bool, list[str]]:
        """Check for red flags in vehicle listing.

        Returns:
            (has_red_flags, list of red flags)
        """
        red_flags = []

        # Check description for red flags
        description_lower = item.description.lower()
        warning_terms = [
            "as is",
            "salvage",
            "rebuilt title",
            "flood damage",
            "needs work",
            "mechanic special",
            "no title"
        ]

        for term in warning_terms:
            if term in description_lower:
                red_flags.append(f"Description contains '{term}'")

        # Check for unrealistic price
        if item.price < 1000:
            red_flags.append("Price is suspiciously low")

        # Check mileage
        mileage = item.category_attributes.get('mileage')
        if mileage and mileage > 200000:
            red_flags.append("Very high mileage (200k+)")

        return len(red_flags) > 0, red_flags


class CustomMarketplaceAgent(MarketplaceAgent):
    """Extended agent with custom evaluation logic."""

    def _evaluate_single_item(self, item: MarketplaceItem, category: str) -> ItemRecommendation:
        """Override evaluation with custom logic for vehicles.

        For vehicles, use domain expertise. For other categories, use base LLM evaluation.
        """
        if category == "vehicles":
            return self._evaluate_vehicle_with_expertise(item)
        else:
            # Fall back to base LLM evaluation
            return super()._evaluate_single_item(item, category)

    def _evaluate_vehicle_with_expertise(self, item: MarketplaceItem) -> ItemRecommendation:
        """Custom evaluation for vehicles using domain expertise."""

        # Use expert evaluators
        price_score = VehicleExpert.evaluate_vehicle_price(item)
        mileage_score = VehicleExpert.evaluate_vehicle_mileage(item)
        has_red_flags, red_flags = VehicleExpert.check_red_flags(item)

        # Calculate distance score (closer is better)
        distance = item.location.distance_from_home or 0
        max_distance = self.config.search_config.max_distance_miles
        distance_score = max(0, 10 - (distance / max_distance * 10))

        # For quality and seller scores, still use LLM (or implement more custom logic)
        # This is a hybrid approach
        llm_recommendation = super()._evaluate_single_item(item, "vehicles")

        # Combine custom scores with LLM scores
        scores = RecommendationScores(
            price_score=price_score,
            quality_score=llm_recommendation.scores.quality_score * 0.7 if not has_red_flags else 3.0,
            distance_score=distance_score,
            seller_reliability=llm_recommendation.scores.seller_reliability
        )

        # Calculate weighted score
        weights = {
            'price_score': self.config.recommendation_weights.price_score,
            'quality_score': self.config.recommendation_weights.quality_score,
            'distance_score': self.config.recommendation_weights.distance_score,
            'seller_reliability': self.config.recommendation_weights.seller_reliability
        }
        overall_score = scores.calculate_weighted_score(weights)

        # Build custom reasoning
        reasoning = f"Vehicle Expert Analysis: "
        reasoning += f"Price is {'excellent' if price_score >= 8 else 'good' if price_score >= 6 else 'fair'}. "
        reasoning += f"Mileage is {'low' if mileage_score >= 8 else 'average' if mileage_score >= 6 else 'high'} for the year. "

        if has_red_flags:
            reasoning += f"⚠️ Red flags detected: {', '.join(red_flags)}. "

        # Combine with LLM reasoning
        reasoning += f"\n\nLLM Analysis: {llm_recommendation.reasoning}"

        # Build pros/cons
        pros = llm_recommendation.pros.copy()
        cons = llm_recommendation.cons.copy()

        if price_score >= 8:
            pros.insert(0, "Priced below market value")
        if mileage_score >= 8:
            pros.insert(0, "Low mileage for the year")

        if red_flags:
            cons.extend(red_flags)

        return ItemRecommendation(
            item=item,
            scores=scores,
            overall_score=overall_score,
            reasoning=reasoning,
            pros=pros,
            cons=cons,
            recommended=overall_score >= self.config.min_recommendation_score and not has_red_flags
        )


def main():
    """Example usage of custom agent."""
    from dotenv import load_dotenv

    load_dotenv()

    # Load config
    config = AgentConfig.from_yaml("config.yaml")

    # Create custom agent
    agent = CustomMarketplaceAgent(config)

    # Run for vehicles
    recommendations = agent.run("vehicles")

    print(f"\nFound {len(recommendations)} vehicle recommendations using custom evaluator\n")

    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec.item.title}")
        print(f"   Score: {rec.overall_score:.1f}/10")
        print(f"   Price Score: {rec.scores.price_score:.1f} (custom)")
        print(f"   Distance: {rec.item.location.distance_from_home:.1f} miles")
        print()


if __name__ == "__main__":
    main()
