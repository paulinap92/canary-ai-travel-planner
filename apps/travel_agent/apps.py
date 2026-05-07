"""Travel agent Django app configuration."""

from django.apps import AppConfig


class TravelAgentConfig(AppConfig):
    """Configuration for the travel agent app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.travel_agent"
