"""Database models for the custom article-to-planner workflow."""

from django.db import models


class TravelWorkflow(models.Model):
    """Stores one user workflow from article summaries to final approved plan."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUMMARY_READY = "summary_ready", "Summary ready"
        SUMMARY_APPROVED = "summary_approved", "Summary approved"
        PLAN_READY = "plan_ready", "Plan ready"
        PLAN_APPROVED = "plan_approved", "Plan approved"

    island = models.CharField(max_length=120)
    interests = models.TextField()
    urls = models.JSONField(default=list, blank=True)
    article_summaries = models.JSONField(default=list, blank=True)
    aggregated_summary = models.JSONField(default=dict, blank=True)
    approved_summary = models.JSONField(default=dict, blank=True)
    planner_input = models.JSONField(default=dict, blank=True)
    coordinates = models.JSONField(default=dict, blank=True)
    weather_data = models.JSONField(default=dict, blank=True)
    places_data = models.JSONField(default=list, blank=True)
    plan = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=32,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        """Return a readable workflow label."""
        return f"{self.island} - {self.status} - {self.created_at:%Y-%m-%d %H:%M}"
