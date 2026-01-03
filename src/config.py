"""Configuration management for the Facebook Marketplace Agent."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
import yaml
from pathlib import Path


class CategoryFilter(BaseModel):
    """Filters for a specific category."""
    min_price: Optional[int] = None
    max_price: Optional[int] = None
    min_year: Optional[int] = None
    max_mileage: Optional[int] = None
    min_bedrooms: Optional[int] = None
    min_square_feet: Optional[int] = None
    # Add more category-specific filters as needed


class CategoryConfig(BaseModel):
    """Configuration for a search category."""
    name: str
    enabled: bool = True
    facebook_category_id: str
    filters: CategoryFilter
    evaluation_params: List[str] = Field(default_factory=list)


class SearchConfig(BaseModel):
    """Search parameters configuration."""
    time_window_hours: int = 24
    max_distance_miles: float = 50.0
    max_items_per_category: int = 20


class RecommendationWeights(BaseModel):
    """Weights for recommendation scoring."""
    price_score: float = 0.30
    quality_score: float = 0.25
    distance_score: float = 0.20
    seller_reliability: float = 0.25

    @field_validator('price_score', 'quality_score', 'distance_score', 'seller_reliability')
    @classmethod
    def check_weight_range(cls, v: float) -> float:
        """Ensure weights are between 0 and 1."""
        if not 0 <= v <= 1:
            raise ValueError('Weight must be between 0 and 1')
        return v

    def validate_total(self) -> None:
        """Ensure weights sum to 1.0."""
        total = self.price_score + self.quality_score + self.distance_score + self.seller_reliability
        if not abs(total - 1.0) < 0.01:  # Allow small floating point errors
            raise ValueError(f'Weights must sum to 1.0, got {total}')


class OutputConfig(BaseModel):
    """Output configuration."""
    save_to_file: bool = True
    output_path: str = "./recommendations"
    enable_notifications: bool = False


class AgentConfig(BaseModel):
    """Main configuration for the agent."""
    llm_provider: str = "openai"
    llm_model: str = "gpt-4"
    search_config: SearchConfig
    categories: List[CategoryConfig]
    recommendation_weights: RecommendationWeights
    min_recommendation_score: float = 6.0
    output: OutputConfig

    @field_validator('llm_provider')
    @classmethod
    def validate_llm_provider(cls, v: str) -> str:
        """Ensure valid LLM provider."""
        if v not in ["openai", "anthropic"]:
            raise ValueError('llm_provider must be "openai" or "anthropic"')
        return v

    def model_post_init(self, __context: Any) -> None:
        """Validate configuration after initialization."""
        self.recommendation_weights.validate_total()

    @classmethod
    def from_yaml(cls, config_path: str) -> "AgentConfig":
        """Load configuration from YAML file."""
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(path, 'r') as f:
            config_dict = yaml.safe_load(f)

        return cls(**config_dict)

    def get_enabled_categories(self) -> List[CategoryConfig]:
        """Get list of enabled categories."""
        return [cat for cat in self.categories if cat.enabled]
