"""URL routes for the custom article-to-planner workflow."""

from django.urls import path
from apps.travel_agent import views

urlpatterns = [
    path("health/", views.health),
    path("summaries/", views.create_summary),
    path("workflows/<int:workflow_id>/", views.workflow_detail),
    # path("workflows/<int:workflow_id>/regenerate-summary/", views.regenerate_summary),
    path("workflows/<int:workflow_id>/approve-summary/", views.approve_summary),
    path("workflows/<int:workflow_id>/plan/", views.create_plan),
    path("workflows/<int:workflow_id>/approve-plan/", views.approve_plan),
]
