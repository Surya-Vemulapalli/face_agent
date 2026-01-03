"""Main entry point for the Facebook Marketplace Agent."""

import argparse
import sys
from pathlib import Path
from dotenv import load_dotenv

from src.config import AgentConfig
from src.agent_graph import MarketplaceAgent
from src.utils import setup_logging, save_recommendations, print_recommendations_summary


def main():
    """Run the Facebook Marketplace Agent."""
    parser = argparse.ArgumentParser(
        description="Facebook Marketplace Agent - Find and recommend items based on your preferences"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="Path to configuration file (default: config.yaml)"
    )
    parser.add_argument(
        "--category",
        type=str,
        help="Specific category to search (overrides config)"
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)"
    )
    parser.add_argument(
        "--log-file",
        type=str,
        help="Optional log file path"
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Don't save recommendations to file"
    )

    args = parser.parse_args()

    # Load environment variables
    load_dotenv()

    # Setup logging
    setup_logging(args.log_level, args.log_file)

    # Load configuration
    try:
        config = AgentConfig.from_yaml(args.config)
    except FileNotFoundError:
        print(f"Error: Configuration file not found: {args.config}")
        print("Please create a config.yaml file or specify a different path with --config")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading configuration: {e}")
        sys.exit(1)

    # Determine which categories to search
    if args.category:
        # Search specific category
        categories_to_search = [args.category]
    else:
        # Search all enabled categories
        categories_to_search = [cat.name for cat in config.get_enabled_categories()]

    if not categories_to_search:
        print("No categories enabled in configuration. Please enable at least one category.")
        sys.exit(1)

    print(f"\n{'='*80}")
    print("Facebook Marketplace Agent")
    print(f"{'='*80}")
    print(f"Searching categories: {', '.join(categories_to_search)}")
    print(f"LLM: {config.llm_provider} ({config.llm_model})")
    print(f"Time window: Last {config.search_config.time_window_hours} hours")
    print(f"Max distance: {config.search_config.max_distance_miles} miles")
    print(f"{'='*80}\n")

    # Initialize agent
    try:
        agent = MarketplaceAgent(config)
    except Exception as e:
        print(f"Error initializing agent: {e}")
        print("\nPlease check:")
        print("  1. Your .env file contains valid API keys")
        print("  2. FACEBOOK_ACCESS_TOKEN is set")
        print(f"  3. {config.llm_provider.upper()}_API_KEY is set")
        sys.exit(1)

    # Run agent for each category
    all_recommendations = []
    for category in categories_to_search:
        print(f"\n{'='*80}")
        print(f"Searching category: {category}")
        print(f"{'='*80}\n")

        try:
            recommendations = agent.run(category)
            all_recommendations.extend(recommendations)

            print(f"\nFound {len(recommendations)} recommendations for {category}")

            # Save recommendations if enabled
            if not args.no_save and config.output.save_to_file:
                if recommendations:
                    filepath = save_recommendations(
                        recommendations,
                        category,
                        config.output.output_path
                    )
                    print(f"Saved recommendations to: {filepath}")

        except Exception as e:
            print(f"Error processing category {category}: {e}")
            import traceback
            traceback.print_exc()

    # Print summary
    print(f"\n{'='*80}")
    print("FINAL SUMMARY")
    print(f"{'='*80}")
    print(f"Total categories searched: {len(categories_to_search)}")
    print(f"Total recommendations: {len(all_recommendations)}")
    print(f"{'='*80}\n")

    # Print detailed recommendations
    if all_recommendations:
        print_recommendations_summary(all_recommendations)
    else:
        print("\nNo items found matching your criteria.")
        print("\nTry:")
        print("  - Expanding your search radius")
        print("  - Adjusting price filters")
        print("  - Increasing the time window")

    print("\n" + "="*80)
    print("Agent run completed!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
