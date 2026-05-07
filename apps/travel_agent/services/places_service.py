"""Service for retrieving points of interest based on user interests.

This module maps user-defined interests to Geoapify place categories and
retrieves nearby points of interest using geographic coordinates.
"""

from apps.travel_agent.clients.geoapify_client import GeoapifyClient


INTEREST_TO_CATEGORIES = {
    "food": ["catering.restaurant", "catering.cafe"],
    "nature": ["natural", "leisure.park"],
    "beaches": ["beach"],
    "culture": ["entertainment.museum", "tourism.sights"],
    "walking": ["tourism.sights", "leisure.park"],
    "nightlife": ["catering.bar", "entertainment"],
}


class PlacesService:
    """Retrieves places of interest based on user preferences.

    Converts user interests into Geoapify category filters and queries
    the Geoapify API for nearby locations.

    Attributes:
        client (GeoapifyClient): Client used to fetch places data.
    """

    def __init__(self) -> None:
        """Initializes the service with a Geoapify client."""
        self.client = GeoapifyClient()

    def get_places(
        self,
        latitude: float,
        longitude: float,
        interests: str | list[str],
        limit: int = 25,
    ) -> list[dict]:
        """Returns places matching user interests near given coordinates.

        Args:
            latitude (float): Latitude of the location.
            longitude (float): Longitude of the location.
            interests (str | list[str]): User interests as a comma-separated
                string or list (e.g., "food, nature").
            limit (int): Maximum number of places to return.

        Returns:
            list[dict]: List of places returned by the Geoapify API.
        """
        categories = self._map_interests_to_categories(interests)

        return self.client.get_places(
            latitude=latitude,
            longitude=longitude,
            categories=categories,
            limit=limit,
        )

    def _map_interests_to_categories(self, interests: str | list[str]) -> list[str]:
        """Maps user interests to Geoapify category filters.

        Args:
            interests (str | list[str]): User interests.

        Returns:
            list[str]: Unique list of Geoapify categories (max 8).
        """
        if isinstance(interests, str):
            interests = [
                item.strip().lower()
                for item in interests.split(",")
                if item.strip()
            ]

        categories: list[str] = []

        for interest in interests:
            categories.extend(
                INTEREST_TO_CATEGORIES.get(interest, ["tourism.sights"])
            )

        # Remove duplicates while preserving order and limit size
        return list(dict.fromkeys(categories))[:8]