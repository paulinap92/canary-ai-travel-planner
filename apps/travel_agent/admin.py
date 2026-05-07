"""Admin registration for travel workflows."""

from django.contrib import admin
from apps.travel_agent.models import TravelWorkflow


@admin.register(TravelWorkflow)
class TravelWorkflowAdmin(admin.ModelAdmin):
    """Admin view for stored workflows."""

    list_display = ("id", "island", "status", "created_at", "updated_at")
    search_fields = ("island", "interests")
    list_filter = ("status", "created_at")
