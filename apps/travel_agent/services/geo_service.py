"""Geolocation service for resolving destination names into coordinates."""

from apps.travel_agent.clients.open_meteo_client import OpenMeteoClient


class GeoService:
    """Resolves destination names into geographic coordinates.

    Provides a simple abstraction over the Open-Meteo geocoding API.
    Converts human-readable locations (e.g., "Tenerife", "Costa Adeje")
    into latitude and longitude values used by other services such as
    weather forecasting and place discovery.

    Attributes:
        client (OpenMeteoClient): Client used to perform geocoding requests.
    """

    def __init__(self) -> None:
        """Initializes the service with an Open-Meteo client."""
        self.client = OpenMeteoClient()

    def get_coordinates(self, destination: str) -> dict:
        """Returns geographic coordinates for a given destination.

        Args:
            destination (str): Location name (e.g., city, region, or place).

        Returns:
            dict: Dictionary containing:
                - name (str): Resolved location name
                - country (str): Country name
                - latitude (float): Latitude coordinate
                - longitude (float): Longitude coordinate

        Raises:
            ValueError: If the destination cannot be resolved.
        """
        return self.client.geocode(destination)