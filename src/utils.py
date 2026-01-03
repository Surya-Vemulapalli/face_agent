"""Utility functions for the marketplace agent."""

import json
import logging
from pathlib import Path
from typing import List
from datetime import datetime

from .models import ItemRecommendation


def setup_logging(log_level: str = "INFO", log_file: str = None) -> None:
    """Configure logging for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional file path to write logs to
    """
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

    handlers = [logging.StreamHandler()]

    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))

    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=handlers
    )


def save_recommendations(
    recommendations: List[ItemRecommendation],
    category: str,
    output_dir: str = "./recommendations"
) -> str:
    """Save recommendations to a JSON file.

    Args:
        recommendations: List of recommendations to save
        category: Category name
        output_dir: Directory to save recommendations

    Returns:
        Path to saved file
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{category}_{timestamp}.json"
    filepath = output_path / filename

    # Convert to dict for JSON serialization
    data = {
        "category": category,
        "timestamp": datetime.now().isoformat(),
        "total_recommendations": len(recommendations),
        "recommendations": [rec.model_dump() for rec in recommendations]
    }

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, default=str)

    return str(filepath)


def format_recommendation_summary(recommendation: ItemRecommendation) -> str:
    """Format a recommendation as a readable summary.

    Args:
        recommendation: Recommendation to format

    Returns:
        Formatted string
    """
    item = recommendation.item
    scores = recommendation.scores

    summary = f"""
{'='*80}
{item.title}
{'='*80}
Price: ${item.price} {item.currency}
Distance: {item.location.distance_from_home:.1f} miles
Posted: {item.posted_date.strftime('%Y-%m-%d %H:%M')}
Location: {item.location.city}, {item.location.state}
URL: {item.url}

OVERALL SCORE: {recommendation.overall_score:.1f}/10 {'✓ RECOMMENDED' if recommendation.recommended else '✗ NOT RECOMMENDED'}

DETAILED SCORES:
  - Price Value:      {scores.price_score:.1f}/10
  - Quality:          {scores.quality_score:.1f}/10
  - Distance:         {scores.distance_score:.1f}/10
  - Seller Reliability: {scores.seller_reliability:.1f}/10

REASONING:
{recommendation.reasoning}

PROS:
"""
    for pro in recommendation.pros:
        summary += f"  + {pro}\n"

    summary += "\nCONS:\n"
    for con in recommendation.cons:
        summary += f"  - {con}\n"

    if item.category_attributes:
        summary += "\nCATEGORY DETAILS:\n"
        for key, value in item.category_attributes.items():
            if value is not None:
                summary += f"  {key}: {value}\n"

    return summary


def print_recommendations_summary(recommendations: List[ItemRecommendation]) -> None:
    """Print a summary of all recommendations.

    Args:
        recommendations: List of recommendations
    """
    if not recommendations:
        print("\nNo recommendations found matching your criteria.")
        return

    print(f"\n{'='*80}")
    print(f"FOUND {len(recommendations)} RECOMMENDED ITEMS")
    print(f"{'='*80}\n")

    for i, rec in enumerate(recommendations, 1):
        print(f"\n[{i}] {format_recommendation_summary(rec)}")
        print()
