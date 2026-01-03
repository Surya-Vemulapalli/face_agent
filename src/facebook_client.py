"""Facebook Graph API client for Marketplace search."""

import os
import requests
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

logger = logging.getLogger(__name__)


class FacebookMarketplaceClient:
    """Client for interacting with Facebook Graph API to search Marketplace."""

    BASE_URL = "https://graph.facebook.com/v18.0"

    def __init__(self, access_token: Optional[str] = None):
        """Initialize the Facebook client.

        Args:
            access_token: Facebook Graph API access token. If not provided,
                         will try to get from FACEBOOK_ACCESS_TOKEN env var.
        """
        self.access_token = access_token or os.getenv("FACEBOOK_ACCESS_TOKEN")
        if not self.access_token:
            raise ValueError(
                "Facebook access token is required. "
                "Provide it as argument or set FACEBOOK_ACCESS_TOKEN env variable."
            )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make a request to Facebook Graph API with retry logic.

        Args:
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            JSON response from API

        Raises:
            requests.HTTPError: If request fails after retries
        """
        url = f"{self.BASE_URL}/{endpoint}"
        params = params or {}
        params['access_token'] = self.access_token

        response = requests.get(url, params=params)
        response.raise_for_status()

        return response.json()

    def search_marketplace(
        self,
        category: str,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius_miles: Optional[float] = None,
        since_hours: int = 24,
        limit: int = 20,
        **additional_filters
    ) -> List[Dict[str, Any]]:
        """Search Facebook Marketplace for items.

        Note: This is a simplified implementation. The actual Facebook Graph API
        for Marketplace search may have different endpoints and parameters.
        You'll need to adjust based on Facebook's actual API documentation.

        Args:
            category: Category to search (e.g., 'vehicles', 'property_rentals')
            min_price: Minimum price filter
            max_price: Maximum price filter
            latitude: Location latitude for proximity search
            longitude: Location longitude for proximity search
            radius_miles: Search radius in miles
            since_hours: Only return items posted within this many hours
            limit: Maximum number of results to return
            **additional_filters: Additional category-specific filters

        Returns:
            List of marketplace items as dictionaries
        """
        logger.info(f"Searching marketplace for category: {category}")

        # Calculate the timestamp for filtering recent items
        since_timestamp = int((datetime.now() - timedelta(hours=since_hours)).timestamp())

        # Build search parameters
        # NOTE: These parameters are illustrative. Facebook's actual Marketplace API
        # may use different parameter names and structure.
        params = {
            'fields': ','.join([
                'id',
                'name',
                'description',
                'price',
                'currency',
                'created_time',
                'location',
                'marketplace_listing_title',
                'marketplace_listing_category',
                'image',
                'url'
            ]),
            'limit': limit,
        }

        # Add filters
        if min_price is not None:
            params['min_price'] = min_price
        if max_price is not None:
            params['max_price'] = max_price
        if latitude is not None and longitude is not None:
            params['latitude'] = latitude
            params['longitude'] = longitude
        if radius_miles is not None:
            params['radius'] = int(radius_miles * 1609.34)  # Convert miles to meters

        # Add category-specific filters
        params.update(additional_filters)

        try:
            # NOTE: The actual endpoint for marketplace search needs to be determined
            # from Facebook's Graph API documentation. This is a placeholder.
            # Common patterns might be:
            # - /marketplace/search
            # - /me/marketplace_search
            # - /{page-id}/feed with marketplace filters

            endpoint = f"marketplace/search"  # Placeholder endpoint

            response_data = self._make_request(endpoint, params)

            items = response_data.get('data', [])

            # Filter by time if the API doesn't support it natively
            filtered_items = [
                item for item in items
                if self._is_recent(item.get('created_time'), since_hours)
            ]

            logger.info(f"Found {len(filtered_items)} items for category {category}")
            return filtered_items

        except requests.HTTPError as e:
            logger.error(f"Error searching marketplace: {e}")
            logger.error(f"Response: {e.response.text if hasattr(e, 'response') else 'N/A'}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error searching marketplace: {e}")
            return []

    def _is_recent(self, created_time_str: Optional[str], hours: int) -> bool:
        """Check if an item was created within the specified hours.

        Args:
            created_time_str: ISO format datetime string
            hours: Number of hours to check

        Returns:
            True if item is recent, False otherwise
        """
        if not created_time_str:
            return False

        try:
            created_time = datetime.fromisoformat(created_time_str.replace('Z', '+00:00'))
            cutoff_time = datetime.now(created_time.tzinfo) - timedelta(hours=hours)
            return created_time >= cutoff_time
        except (ValueError, AttributeError):
            logger.warning(f"Could not parse created_time: {created_time_str}")
            return False

    def get_seller_info(self, seller_id: str) -> Dict[str, Any]:
        """Get information about a seller.

        Args:
            seller_id: Facebook user ID of the seller

        Returns:
            Seller information dictionary
        """
        try:
            params = {
                'fields': ','.join([
                    'id',
                    'name',
                    'created_time',  # Account creation time
                    'link'
                ])
            }
            return self._make_request(f"{seller_id}", params)
        except Exception as e:
            logger.error(f"Error fetching seller info for {seller_id}: {e}")
            return {}
