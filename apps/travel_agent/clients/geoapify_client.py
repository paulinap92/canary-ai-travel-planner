"""
Geoapify client for fetching nearby places based on coordinates and category filters.

This client sends requests to the Geoapify Places API and returns a simplified list
of places containing the most relevant fields for travel planning, such as name,
address, category, and coordinates.

Note:
    This class is responsible only for data retrieval and transformation.
    It does not persist any data to the database.
"""
import requests
from django.conf import settings


class GeoapifyClient:
    BASE_URL = "https://api.geoapify.com/v2/places"

    def get_places(
        self,
        latitude: float,
        longitude: float,
        categories: list[str],
        limit: int = 20,
    ) -> list[dict]:
        if not settings.GEOAPIFY_API_KEY:
            raise ValueError("Missing GEOAPIFY_API_KEY")

        response = requests.get(
            self.BASE_URL,
            params={
                "categories": ",".join(categories),
                "filter": f"circle:{longitude},{latitude},12000",
                "bias": f"proximity:{longitude},{latitude}",
                "limit": limit,
                "apiKey": settings.GEOAPIFY_API_KEY,
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()

        places = []
        for feature in data.get("features", []):
            props = feature.get("properties", {})
            places.append(
                {
                    "name": props.get("name", "Unnamed place"),
                    "address": props.get("formatted"),
                    "category": props.get("categories", []),
                    "lat": props.get("lat"),
                    "lon": props.get("lon"),
                }
            )
        return places
