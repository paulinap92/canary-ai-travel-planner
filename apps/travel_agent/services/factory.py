"""Factory functions for building travel agent services.

This module centralizes the creation of OpenAI-based analyzer, aggregator,
planner, and workflow services.

It keeps service initialization in one place, including:
    - OpenAI client creation.
    - LLM model configuration.
    - Prompt loading.
    - Workflow dependency wiring.
"""

import os

from openai import OpenAI

from apps.travel_agent.services.custom_agent.analyzer.aggregator_service import (
    GPTTravelAggregatorService,
)
from apps.travel_agent.services.custom_agent.analyzer.planner_service import (
    GPTTravelPlannerService,
)
from apps.travel_agent.services.custom_agent.analyzer.summary_service import (
    GPTTextAnalyzerService,
)
from apps.travel_agent.services.custom_agent.loader.gpt_prompts import load_prompts
from apps.travel_agent.services.custom_agent.loader.model import LLMModelParams
from apps.travel_agent.services.geo_service import GeoService
from apps.travel_agent.services.places_service import PlacesService
from apps.travel_agent.services.weather_service import WeatherService
from apps.travel_agent.services.workflow import WorkflowService


def _build_client() -> OpenAI:
    """Creates an OpenAI client.

    Returns:
        OpenAI: Client configured with the `OPENAI_API_KEY` environment
        variable.
    """
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def build_summary_analyzer() -> GPTTextAnalyzerService:
    """Builds the travel article summary analyzer.

    Returns:
        GPTTextAnalyzerService: Analyzer configured with the travel article
        prompt profile.
    """
    return GPTTextAnalyzerService(
        client=_build_client(),
        llm_model_params=LLMModelParams(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            temperature=0.3,
            prompts=load_prompts("prompts/prompts_travel_article.yaml"),
        ),
    )


def build_aggregator() -> GPTTravelAggregatorService:
    """Builds the travel summary aggregator.

    Returns:
        GPTTravelAggregatorService: Aggregator configured with the travel
        aggregation prompt profile.
    """
    return GPTTravelAggregatorService(
        client=_build_client(),
        llm_model_params=LLMModelParams(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            temperature=0.3,
            prompts=load_prompts("prompts/prompts_travel_aggregator.yaml"),
        ),
    )


def build_planner_analyzer() -> GPTTravelPlannerService:
    """Builds the travel planner analyzer.

    Returns:
        GPTTravelPlannerService: Planner configured with the travel itinerary
        prompt profile.
    """
    return GPTTravelPlannerService(
        client=_build_client(),
        llm_model_params=LLMModelParams(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            temperature=0.3,
            prompts=load_prompts("prompts/prompts_travel_planner.yaml"),
        ),
    )


def build_workflow_service() -> WorkflowService:
    """Builds the full travel planning workflow service.

    Returns:
        WorkflowService: Workflow service with all required analyzer,
        aggregator, planner, geocoding, weather, and places dependencies.
    """
    return WorkflowService(
        summary_analyzer=build_summary_analyzer(),
        summary_aggregator=build_aggregator(),
        planner_analyzer=build_planner_analyzer(),
        geo_service=GeoService(),
        weather_service=WeatherService(),
        places_service=PlacesService(),
    )