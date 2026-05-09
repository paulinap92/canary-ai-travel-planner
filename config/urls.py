"""Project URL configuration."""

from django.contrib import admin
from django.urls import include, path
from django.http import JsonResponse


def root_health(_request):
    return JsonResponse({"status": "ok", "service": "custom-agent-django-mvp"})

urlpatterns = [
    path("", root_health),
    path("admin/", admin.site.urls),
    path("api/agent/", include("apps.travel_agent.urls")),
]
