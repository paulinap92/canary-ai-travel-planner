"""Workflow service for summary approval and travel planning.

This module coordinates the full travel planning workflow:

    1. Generate source summaries from provided travel content.
    2. Aggregate source summaries into one destination summary.
    3. Save the workflow state in the database.
    4. Approve or edit the summary.
    5. Generate a personalized travel plan using weather and places data.
"""

from apps.travel_agent.models import TravelWorkflow
from apps.travel_agent.services.custom_agent.analyzer.model import PlannerInput


class WorkflowService:
    """Coordinates summary generation, approval, and itinerary creation.

    Attributes:
        summary_analyzer: Service used to analyze individual source texts.
        summary_aggregator: Service used to aggregate multiple summaries.
        planner_analyzer: Service used to generate travel plans.
        geo_service: Service used to resolve coordinates.
        weather_service: Service used to retrieve weather forecasts.
        places_service: Service used to retrieve points of interest.
    """

    def __init__(
        self,
        summary_analyzer,
        summary_aggregator,
        planner_analyzer,
        geo_service,
        weather_service,
        places_service,
    ):
        """Initializes the workflow service with all required dependencies."""
        self.summary_analyzer = summary_analyzer
        self.summary_aggregator = summary_aggregator
        self.planner_analyzer = planner_analyzer
        self.geo_service = geo_service
        self.weather_service = weather_service
        self.places_service = places_service

    def generate_summary(
        self,
        island: str,
        interests: list[str],
        sources: list[str],
    ) -> dict:
        """Generates source summaries and creates a workflow record.

        Args:
            island (str): Target Canary Island.
            interests (list[str]): User interests used for personalization.
            sources (list[str]): Source texts or URLs to summarize.

        Returns:
            dict: Workflow metadata, source summaries, and aggregated summary.
        """
        source_summaries = []

        for source in sources:
            summary = self.summary_analyzer.analyze(
                source,
                island=island,
                interests=interests,
            )
            source_summaries.append(summary.to_dict())

        aggregated_summary = self.summary_aggregator.aggregate(
            source_summaries,
            island=island,
            interests=interests,
        )

        workflow = TravelWorkflow.objects.create(
            island=island,
            interests=interests,
            urls=sources,
            article_summaries=source_summaries,
            aggregated_summary=aggregated_summary.to_dict(),
            status=TravelWorkflow.Status.SUMMARY_READY,
        )

        return {
            "workflow_id": workflow.id,
            "status": workflow.status,
            "island": workflow.island,
            "interests": workflow.interests,
            "article_summaries": workflow.article_summaries,
            "aggregated_summary": workflow.aggregated_summary,
        }

    def approve_summary(
        self,
        workflow_id: int,
        approved_summary: dict | str,
    ) -> dict:
        """Approves a summary before travel plan generation.

        Args:
            workflow_id (int): ID of the workflow to update.
            approved_summary (dict | str): Approved or edited summary content.

        Returns:
            dict: Updated workflow approval data.
        """
        workflow = TravelWorkflow.objects.get(id=workflow_id)

        workflow.approved_summary = approved_summary
        workflow.status = "summary_approved"
        workflow.save(update_fields=["approved_summary", "status", "updated_at"])

        return {
            "workflow_id": workflow.id,
            "status": workflow.status,
            "approved_summary": workflow.approved_summary,
        }

    def generate_plan(
        self,
        workflow_id: int,
        days: int,
        budget: str,
        transport: str,
        base_place: str,
        start_date=None,
    ) -> dict:
        """Generates a travel plan using an approved summary.

        Args:
            workflow_id (int): ID of the workflow with an approved summary.
            days (int): Number of itinerary days to generate.
            budget (str): User budget level.
            transport (str): Preferred transport mode.
            base_place (str): Base location used for coordinates and nearby places.
            start_date: Optional itinerary start date.

        Returns:
            dict: Workflow ID, status, and generated travel plan.

        Raises:
            ValueError: If the workflow does not have an approved summary.
        """
        workflow = TravelWorkflow.objects.get(id=workflow_id)

        if not workflow.approved_summary:
            raise ValueError("Cannot generate plan before summary approval.")

        coordinates = self.geo_service.get_coordinates(base_place)

        weather = self.weather_service.get_weather(
            latitude=coordinates["latitude"],
            longitude=coordinates["longitude"],
            days=days,
            start_date=start_date,
        )

        places = self.places_service.get_places(
            latitude=coordinates["latitude"],
            longitude=coordinates["longitude"],
            interests=workflow.interests,
        )

        planner_input = PlannerInput(
            island=workflow.island,
            interests=workflow.interests,
            days=days,
            budget=budget,
            transport=transport,
            base_place=base_place,
            start_date=str(start_date) if start_date else None,
            approved_summary=workflow.approved_summary,
            weather=weather,
            places=places,
        )

        plan = self.planner_analyzer.analyze(planner_input)
        plan_dict = self._plan_to_dict(plan)

        workflow.plan = plan_dict
        workflow.status = "plan_ready"
        workflow.save(update_fields=["plan", "status", "updated_at"])

        return {
            "workflow_id": workflow.id,
            "status": workflow.status,
            "plan": plan_dict,
        }

    @staticmethod
    def _to_dict(value):
        """Converts analyzer output to a dictionary when possible.

        Args:
            value: Analyzer output value.

        Returns:
            dict: Dictionary representation of the value.
        """
        if isinstance(value, dict):
            return value

        if hasattr(value, "model_dump"):
            return value.model_dump()

        if hasattr(value, "__dict__"):
            return value.__dict__

        return {"content": str(value)}

    @staticmethod
    def _plan_to_dict(plan) -> dict:
        """Converts a travel plan object into a dictionary.

        Args:
            plan: Travel plan output object.

        Returns:
            dict: Serializable travel plan representation.
        """
        return {
            "title": plan.title,
            "overview": plan.overview,
            "days": [
                {
                    "day": day.day,
                    "title": day.title,
                    "date": str(day.date) if day.date else None,
                    "morning": day.morning,
                    "afternoon": day.afternoon,
                    "evening": day.evening,
                    "food_suggestion": day.food_suggestion,
                    "weather_note": day.weather_note,
                }
                for day in plan.days
            ],
            "practical_notes": plan.practical_notes,
            "weather_notes": plan.weather_notes,
            "source_summary_used": plan.source_summary_used,
        }