"""
travel_summary_model.py

Defines structured output models for travel-oriented article analysis and
itinerary generation.

This module contains data classes used to represent travel-relevant
information extracted from articles, blog posts, destination guides, and
external travel-planning services.

The goal of these models is to transform raw LLM output and API-enriched
data into structured formats that can be reused in itinerary generation,
destination briefings, recommendation workflows, and future analytics.

Typical use cases:
    - Summarizing destination blog articles.
    - Extracting practical travel tips from guide content.
    - Preparing structured context for itinerary generation.
    - Representing generated day-by-day travel plans.
    - Supporting travel planning systems with LLM-based enrichment.
"""

from dataclasses import dataclass, field, asdict


@dataclass
class TravelCategories:
    """Represents travel-relevant information extracted from one article.

    Groups the most important structured elements needed for travel planning.
    This model is typically produced by an LLM after analyzing an article
    in the context of a destination and user interests.

    Attributes:
        destination_focus (str): Short summary of the article's relevance for
            the traveler.
        relevant_highlights (list[str]): Activities, areas, themes, or
            experiences relevant to the user's interests.
        important_places (list[str]): Places, attractions, or areas that may
            be useful when planning an itinerary.
        practical_tips (list[str]): Practical suggestions such as timing,
            route hints, local advice, or booking recommendations.
        warnings_or_limitations (list[str]): Warnings, constraints, or
            limitations such as crowds, access issues, weather sensitivity,
            or booking requirements.
    """

    destination_focus: str
    relevant_highlights: list[str] = field(default_factory=list)
    important_places: list[str] = field(default_factory=list)
    practical_tips: list[str] = field(default_factory=list)
    warnings_or_limitations: list[str] = field(default_factory=list)

    def __repr__(self) -> str:
        """Returns a readable multi-section representation.

        The formatted output is useful for debugging, CLI output, prompt
        preparation, and quick inspection during development.

        Returns:
            str: Formatted representation of the travel categories.
        """
        highlights_str = "\n    ".join(
            f"- {item}" for item in self.relevant_highlights
        )
        places_str = "\n    ".join(
            f"- {item}" for item in self.important_places
        )
        tips_str = "\n    ".join(
            f"- {item}" for item in self.practical_tips
        )
        warnings_str = "\n    ".join(
            f"- {item}" for item in self.warnings_or_limitations
        )

        return (
            f"Destination focus:\n    {self.destination_focus}\n\n"
            f"Relevant highlights:\n    {highlights_str}\n\n"
            f"Important places:\n    {places_str}\n\n"
            f"Practical tips:\n    {tips_str}\n\n"
            f"Warnings or limitations:\n    {warnings_str}\n\n"
        )

    def to_dict(self) -> dict:
        """Converts the travel categories to a dictionary.

        Returns:
            dict: Dictionary representation of the data class.
        """
        return asdict(self)


@dataclass
class TravelSummaryOutput:
    """Represents the structured output of travel article analysis.

    Wraps `TravelCategories` into a stable output object used by analyzer
    and aggregator services.

    Attributes:
        categories (TravelCategories): Structured travel-relevant information
            extracted from the analyzed source.
    """

    categories: TravelCategories

    def __repr__(self) -> str:
        """Returns a formatted string representation of the summary output.

        Returns:
            str: Human-readable representation of the summary output.
        """
        return repr(self.categories)

    def to_dict(self) -> dict:
        """Converts the summary output to a dictionary.

        Returns:
            dict: Dictionary representation of the data class.
        """
        return asdict(self)


from dataclasses import dataclass, field
from datetime import date
from typing import Any


@dataclass
class TravelPlanDay:
    """Represents a single day in a generated travel itinerary.

    Attributes:
        day (int): Day number in the itinerary.
        title (str): Short title describing the day.
        date (str | None): Optional date assigned to the itinerary day.
        morning (str): Morning activity recommendation.
        afternoon (str): Afternoon activity recommendation.
        evening (str): Evening activity recommendation.
        food_suggestion (str): Food or restaurant suggestion for the day.
        weather_note (str): Weather-related note for the day.
    """

    day: int
    title: str
    date: str | None = None
    morning: str = ""
    afternoon: str = ""
    evening: str = ""
    food_suggestion: str = ""
    weather_note: str = ""


@dataclass
class TravelPlanOutput:
    """Represents a complete generated travel plan.

    Attributes:
        title (str): Title of the generated itinerary.
        overview (str): General overview of the travel plan.
        days (list[TravelPlanDay]): Day-by-day itinerary.
        practical_notes (list[str]): General practical notes for the traveler.
        weather_notes (list[str]): Weather-related notes and recommendations.
        source_summary_used (bool): Indicates whether an approved source
            summary was used during plan generation.
    """

    title: str
    overview: str
    days: list[TravelPlanDay] = field(default_factory=list)
    practical_notes: list[str] = field(default_factory=list)
    weather_notes: list[str] = field(default_factory=list)
    source_summary_used: bool = True


@dataclass
class PlannerInput:
    """Represents input data required to generate a travel plan.

    Combines user preferences, approved LLM-generated context, weather data,
    and places data into one object passed to the planner service.

    Attributes:
        island (str): Target Canary Island.
        interests (str): User interests used to personalize the itinerary.
        days (int): Number of itinerary days to generate.
        budget (str): Budget level selected by the user.
        transport (str): Preferred transport mode.
        base_place (str): Main location or base area for the trip.
        approved_summary (Any): Approved summary or structured context used
            as planning input.
        weather (dict): Weather data retrieved from an external API.
        places (list[dict]): Places data retrieved from an external API.
        start_date (date | None): Optional trip start date.
    """

    island: str
    interests: str
    days: int
    budget: str
    transport: str
    base_place: str
    approved_summary: Any
    weather: dict
    places: list[dict]
    start_date: date | None = None