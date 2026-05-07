"""DRF serializers for the custom agent workflow."""

from rest_framework import serializers
from apps.travel_agent.models import TravelWorkflow


class SummaryRequestSerializer(serializers.Serializer):
    """Input for generating article summaries."""

    island = serializers.CharField(max_length=120)
    interests = serializers.CharField()
    urls = serializers.ListField(
        child=serializers.URLField(),
        min_length=1,
        max_length=6,
    )


class SummaryApprovalSerializer(serializers.Serializer):
    """Input for accepting or editing the aggregated summary."""

    approved_summary = serializers.JSONField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True)


class PlanRequestSerializer(serializers.Serializer):
    """Input for generating the final plan after summary approval."""

    days = serializers.IntegerField(min_value=1, max_value=14, default=3)

    budget_level = serializers.ChoiceField(
        choices=["low", "medium", "high"],
        default="medium",
    )

    transport_mode = serializers.CharField(default="car")

    base_place = serializers.CharField(max_length=120)

    start_date = serializers.DateField(required=False, allow_null=True)

    # 👇 opcjonalne — zostaw tylko jeśli chcesz używać w plannerze
    travel_style = serializers.CharField(
        required=False,
        default="balanced",
        allow_blank=True,
    )


class TravelWorkflowSerializer(serializers.ModelSerializer):
    """Output serializer for the saved workflow."""

    class Meta:
        model = TravelWorkflow
        fields = "__all__"