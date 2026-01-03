"""Data models for marketplace items and recommendations."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class ItemLocation(BaseModel):
    """Location information for a marketplace item."""
    latitude: float
    longitude: float
    city: Optional[str] = None
    state: Optional[str] = None
    distance_from_home: Optional[float] = None  # in miles


class SellerInfo(BaseModel):
    """Information about the seller."""
    seller_id: str
    name: Optional[str] = None
    profile_url: Optional[str] = None
    member_since: Optional[datetime] = None
    response_rate: Optional[float] = None
    # Additional seller metrics can be added


class MarketplaceItem(BaseModel):
    """Represents a Facebook Marketplace item."""
    item_id: str
    title: str
    description: str
    price: float
    currency: str = "USD"
    category: str
    posted_date: datetime
    location: ItemLocation
    seller: SellerInfo
    images: List[str] = Field(default_factory=list)
    url: str

    # Category-specific attributes (stored as dict for flexibility)
    category_attributes: Dict[str, Any] = Field(default_factory=dict)

    # Raw data from API
    raw_data: Dict[str, Any] = Field(default_factory=dict)


class RecommendationScores(BaseModel):
    """Individual scores for recommendation criteria."""
    price_score: float = Field(ge=0, le=10, description="Score based on price value (0-10)")
    quality_score: float = Field(ge=0, le=10, description="Score based on item quality (0-10)")
    distance_score: float = Field(ge=0, le=10, description="Score based on distance (0-10)")
    seller_reliability: float = Field(ge=0, le=10, description="Score based on seller (0-10)")

    def calculate_weighted_score(self, weights: Dict[str, float]) -> float:
        """Calculate weighted total score."""
        return (
            self.price_score * weights.get('price_score', 0.25) +
            self.quality_score * weights.get('quality_score', 0.25) +
            self.distance_score * weights.get('distance_score', 0.25) +
            self.seller_reliability * weights.get('seller_reliability', 0.25)
        )


class ItemRecommendation(BaseModel):
    """Recommendation for a marketplace item."""
    item: MarketplaceItem
    scores: RecommendationScores
    overall_score: float = Field(ge=0, le=10, description="Weighted overall score (0-10)")
    reasoning: str = Field(description="LLM's reasoning for the recommendation")
    pros: List[str] = Field(default_factory=list)
    cons: List[str] = Field(default_factory=list)
    recommended: bool = Field(description="Whether this item is recommended")


class AgentState(BaseModel):
    """State object for the LangGraph agent."""

    class Config:
        arbitrary_types_allowed = True

    # Input
    category: str
    search_params: Dict[str, Any] = Field(default_factory=dict)

    # Intermediate data
    raw_items: List[Dict[str, Any]] = Field(default_factory=list)
    filtered_items: List[MarketplaceItem] = Field(default_factory=list)

    # Output
    recommendations: List[ItemRecommendation] = Field(default_factory=list)

    # Metadata
    errors: List[str] = Field(default_factory=list)
    processing_time: Optional[float] = None
