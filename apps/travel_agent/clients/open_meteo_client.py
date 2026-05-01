"""
Client for geocoding locations and fetching weather forecasts using Open-Meteo.

The client first checks a predefined local dictionary of Canary Islands locations.
If the requested place is not found locally, it falls back to the Open-Meteo
geocoding API.

It also provides access to daily forecast data for a given number of days.

Note:
    This client only retrieves and transforms external API data.
    It does not store any results in the database.
"""
import requests
from apps.travel_agent.constants.locations import CANARY_LOCATIONS
from datetime import date, timedelta

class OpenMeteoClient:
    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

    def geocode(self, place_name: str) -> dict:
        if place_name in CANARY_LOCATIONS:
            coords = CANARY_LOCATIONS[place_name]
            return {
                "name": place_name,
                "country": "Spain",
                "latitude": coords["lat"],
                "longitude": coords["lon"],
            }

        response = requests.get(
            self.GEOCODING_URL,
            params={
                "name": place_name,
                "count": 1,
                "language": "en",
                "format": "json",
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()

        if not data.get("results"):
            raise ValueError(f"Location not found: {place_name}")

        result = data["results"][0]
        return {
            "name": result["name"],
            "country": result.get("country"),
            "latitude": result["latitude"],
            "longitude": result["longitude"],
        }

    def forecast(
        self,
        latitude: float,
        longitude: float,
        days: int,
        start_date: date | None = None,
    ) -> dict:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": ",".join(
                [
                    "weathercode",
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_sum",
                    "windspeed_10m_max",
                ]
            ),
            "timezone": "Europe/Madrid",
        }

        if start_date:
            end_date = start_date + timedelta(days=days - 1)
            params["start_date"] = start_date.isoformat()
            params["end_date"] = end_date.isoformat()
        else:
            params["forecast_days"] = days

        response = requests.get(
            self.FORECAST_URL,
            params=params,
            timeout=20,
        )
        response.raise_for_status()
        return response.json()