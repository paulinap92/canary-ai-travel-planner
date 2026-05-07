"""Weather service for retrieving and summarizing forecast data.

This module provides a service layer over the Open-Meteo forecast client.
It retrieves raw weather data, normalizes daily forecast values, and builds
a short weather summary for travel planning.
"""

from datetime import date

from apps.travel_agent.clients.open_meteo_client import OpenMeteoClient


class WeatherService:
    """Retrieves and summarizes weather forecasts.

    Uses `OpenMeteoClient` to fetch forecast data for given coordinates and
    converts the response into a simplified structure used by the travel
    planner.

    Attributes:
        client (OpenMeteoClient): Client used to retrieve forecast data.
    """

    def __init__(self) -> None:
        """Initializes the service with an Open-Meteo client."""
        self.client = OpenMeteoClient()

    def get_weather(
        self,
        latitude: float,
        longitude: float,
        days: int,
        start_date: date | None = None,
    ) -> dict:
        """Returns a simplified weather forecast for a location.

        Args:
            latitude (float): Latitude of the location.
            longitude (float): Longitude of the location.
            days (int): Number of forecast days to retrieve.
            start_date (date | None): Optional forecast start date.

        Returns:
            dict: Dictionary containing:
                - summary (str): Short weather summary.
                - days (list[dict]): Daily forecast values.
        """
        raw = self.client.forecast(
            latitude=latitude,
            longitude=longitude,
            days=days,
            start_date=start_date,
        )

        daily = raw.get("daily", {})

        forecast_days = []
        times = daily.get("time", [])
        for i, date in enumerate(times):
            forecast_days.append(
                {
                    "date": date,
                    "temp_max": self._get_indexed_value(daily, "temperature_2m_max", i),
                    "temp_min": self._get_indexed_value(daily, "temperature_2m_min", i),
                    "precipitation_sum": self._get_indexed_value(daily, "precipitation_sum", i),
                    "wind_max": self._get_indexed_value(daily, "windspeed_10m_max", i),
                    "weather_code": self._get_indexed_value(daily, "weathercode", i),
                }
            )

        summary = self._build_summary(forecast_days)
        return {"summary": summary, "days": forecast_days}

    def _get_indexed_value(self, data: dict, key: str, idx: int):
        """Safely returns a value from an indexed forecast list.

        Args:
            data (dict): Forecast data containing daily value lists.
            key (str): Key of the value list to read.
            idx (int): Index to retrieve.

        Returns:
            object: Value at the requested index, or `None` if unavailable.
        """
        values = data.get(key, [])
        return values[idx] if idx < len(values) else None

    def _build_summary(self, forecast_days: list[dict]) -> str:
        """Builds a short natural-language weather summary.

        Args:
            forecast_days (list[dict]): Normalized daily forecast values.

        Returns:
            str: Summary describing temperature, rain, and wind conditions.
        """
        if not forecast_days:
            return "No weather data available."

        valid_max = [day["temp_max"] for day in forecast_days if day["temp_max"] is not None]
        avg_max = sum(valid_max) / len(valid_max) if valid_max else 0
        rainy_days = sum(1 for day in forecast_days if (day["precipitation_sum"] or 0) > 1)
        windy_days = sum(1 for day in forecast_days if (day["wind_max"] or 0) > 30)

        return (
            f"Average maximum temperature around {avg_max:.1f}°C. "
            f"Rain expected on {rainy_days} day(s). "
            f"Windy conditions on {windy_days} day(s)."
        )