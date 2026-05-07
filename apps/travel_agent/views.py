# """API views for stateless summary → plan → approval workflow."""
#
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
#
# from apps.travel_agent.models import TravelWorkflow
# from apps.travel_agent.serializers import (
#     SummaryRequestSerializer,
#     PlanRequestSerializer,
# )
#
# from apps.travel_agent.services.custom_agent.analyzer.aggregator_service import GPTTravelAggregatorService
# from apps.travel_agent.services.workflow import WorkflowService
# from apps.travel_agent.services.factory import build_planner_analyzer
#
#
# @api_view(["GET"])
# def health(_request):
#     return Response({"status": "ok"})
#
#
# # -------------------------
# # 1. SUMMARY (NO DB)
# # -------------------------
# @api_view(["POST"])
# def create_summary(request):
#     serializer = SummaryRequestSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
#     data = serializer.validated_data
#
#     result = GPTTravelAggregatorService().generate_summary(
#         urls=data["urls"],
#         island=data["island"],
#         interests=data["interests"],
#     )
#
#     return Response(
#         {
#             "island": data["island"],
#             "interests": data["interests"],
#             "article_summaries": result["article_summaries"],
#             "aggregated_summary": result["aggregated_summary"],
#             "failed_urls": result["failed_urls"],
#         }
#     )
#
#
# # -------------------------
# # 2. PLAN (NO DB)
# # -------------------------
# @api_view(["POST"])
# def create_plan(request):
#     serializer = PlanRequestSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
#     data = serializer.validated_data
#
#     required_fields = ["approved_summary", "island", "interests"]
#     for field in required_fields:
#         if field not in request.data:
#             return Response(
#                 {"detail": f"Missing field: {field}"},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )
#
#     planner = build_planner_analyzer()
#     workflow_service = WorkflowService(planner_analyzer=planner)
#
#     plan = workflow_service._generate_plan_no_db(  # 🔥 helper bez zapisu
#         island=request.data["island"],
#         interests=request.data["interests"],
#         approved_summary=request.data["approved_summary"],
#         days=data["days"],
#         budget=data["budget"],
#         transport=data["transport"],
#         base_place=data["base_place"],
#         start_date=data.get("start_date"),
#     )
#
#     return Response(plan)
#
#
# # -------------------------
# # 3. APPROVE PLAN (SAVE DB)
# # -------------------------
# @api_view(["POST"])
# def approve_plan(request):
#     """Final step — persist everything."""
#
#     required_fields = [
#         "island",
#         "interests",
#         "approved_summary",
#         "planner_input",
#         "coordinates",
#         "weather",
#         "places",
#         "plan",
#     ]
#
#     for field in required_fields:
#         if field not in request.data:
#             return Response(
#                 {"detail": f"Missing field: {field}"},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )
#
#     workflow = TravelWorkflow.objects.create(
#         island=request.data["island"],
#         interests=request.data["interests"],
#         approved_summary=request.data["approved_summary"],
#         planner_input=request.data["planner_input"],
#         coordinates=request.data["coordinates"],
#         weather_data=request.data["weather"],
#         places_data=request.data["places"],
#         plan=request.data["plan"],
#         status=TravelWorkflow.Status.PLAN_APPROVED,
#     )
#
#     return Response(
#         {
#             "message": "Plan saved successfully",
#             "workflow_id": workflow.id,
#         },
#         status=status.HTTP_201_CREATED,
#     )

# """API views for summary → plan → final approval workflow."""
#
# from rest_framework import status
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
#
# from apps.travel_agent.models import TravelWorkflow
# from apps.travel_agent.serializers import PlanRequestSerializer, SummaryRequestSerializer
# from apps.travel_agent.services.factory import build_workflow_service
#
#
# @api_view(["GET"])
# def health(_request):
#     """Health check endpoint."""
#     return Response({"status": "ok"})
#
#
# @api_view(["POST"])
# def create_summary(request):
#     """Generate article summaries and aggregated summary."""
#     serializer = SummaryRequestSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
#     data = serializer.validated_data
#
#     result = build_workflow_service().generate_summary(
#         urls=data["urls"],
#         island=data["island"],
#         interests=data["interests"],
#     )
#
#     return Response(
#         {
#             "island": data["island"],
#             "interests": data["interests"],
#             "article_summaries": result["article_summaries"],
#             "aggregated_summary": result["aggregated_summary"],
#             "failed_urls": result.get("failed_urls", []),
#         },
#         status=status.HTTP_200_OK,
#     )
#
#
# @api_view(["POST"])
# def create_plan(request):
#     """Generate a travel plan from approved summary and planner input."""
#     serializer = PlanRequestSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
#     data = serializer.validated_data
#
#     required_fields = ["island", "interests", "approved_summary"]
#     for field in required_fields:
#         if field not in request.data:
#             return Response(
#                 {"detail": f"Missing field: {field}"},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )
#
#     result = build_workflow_service().generate_plan(
#         island=request.data["island"],
#         interests=request.data["interests"],
#         approved_summary=request.data["approved_summary"],
#         days=data["days"],
#         budget=data["budget"],
#         transport=data["transport"],
#         base_place=data["base_place"],
#         start_date=data.get("start_date"),
#     )
#
#     return Response(result, status=status.HTTP_200_OK)
#
#
# @api_view(["POST"])
# def approve_plan(request):
#     """Persist the approved final plan to the database."""
#     required_fields = [
#         "island",
#         "interests",
#         "approved_summary",
#         "planner_input",
#         "coordinates",
#         "weather",
#         "places",
#         "plan",
#     ]
#
#     for field in required_fields:
#         if field not in request.data:
#             return Response(
#                 {"detail": f"Missing field: {field}"},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )
#
#     workflow = TravelWorkflow.objects.create(
#         island=request.data["island"],
#         interests=request.data["interests"],
#         approved_summary=request.data["approved_summary"],
#         planner_input=request.data["planner_input"],
#         coordinates=request.data["coordinates"],
#         weather_data=request.data["weather"],
#         places_data=request.data["places"],
#         plan=request.data["plan"],
#         status=TravelWorkflow.Status.PLAN_APPROVED,
#     )
#
#     return Response(
#         {
#             "message": "Plan saved successfully.",
#             "workflow_id": workflow.id,
#             "status": workflow.status,
#         },
#         status=status.HTTP_201_CREATED,
#     )

"""API views for stateful summary → approval → plan → approval workflow."""

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.travel_agent.models import TravelWorkflow
from apps.travel_agent.serializers import (
    PlanRequestSerializer,
    SummaryApprovalSerializer,
    SummaryRequestSerializer,
    TravelWorkflowSerializer,
)
from apps.travel_agent.services.factory import build_workflow_service


@api_view(["GET"])
def health(_request):
    return Response({"status": "ok"})


@api_view(["POST"])
def create_summary(request):
    serializer = SummaryRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    result = build_workflow_service().generate_summary(
        island=data["island"],
        interests=data["interests"],
        sources=data["urls"],
    )

    workflow = get_object_or_404(TravelWorkflow, id=result["workflow_id"])
    payload = TravelWorkflowSerializer(workflow).data

    return Response(payload, status=status.HTTP_201_CREATED)


@api_view(["POST"])
def approve_summary(request, workflow_id: int):
    workflow = get_object_or_404(TravelWorkflow, id=workflow_id)

    serializer = SummaryApprovalSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    approved_summary = serializer.validated_data.get(
        "approved_summary",
        workflow.aggregated_summary,
    )

    notes = serializer.validated_data.get("notes")
    if notes:
        if isinstance(approved_summary, dict):
            approved_summary = dict(approved_summary)
            approved_summary["user_notes"] = notes
        else:
            approved_summary = {
                "summary": approved_summary,
                "user_notes": notes,
            }

    result = build_workflow_service().approve_summary(
        workflow_id=workflow.id,
        approved_summary=approved_summary,
    )

    workflow.refresh_from_db()
    return Response(TravelWorkflowSerializer(workflow).data)


@api_view(["POST"])
def create_plan(request, workflow_id: int):
    workflow = get_object_or_404(TravelWorkflow, id=workflow_id)

    if not workflow.approved_summary:
        return Response(
            {"detail": "Approve summary first."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serializer = PlanRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    build_workflow_service().generate_plan(
        workflow_id=workflow.id,
        days=data["days"],
        budget=data["budget_level"],
        transport=data["transport_mode"],
        base_place=data["base_place"],
        start_date=data.get("start_date"),
    )

    workflow.refresh_from_db()
    return Response(TravelWorkflowSerializer(workflow).data)


@api_view(["POST"])
def approve_plan(_request, workflow_id: int):
    workflow = get_object_or_404(TravelWorkflow, id=workflow_id)

    if not workflow.plan:
        return Response(
            {"detail": "Generate plan first."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    plan = dict(workflow.plan)
    plan["approval_status"] = "approved"

    workflow.plan = plan
    workflow.status = TravelWorkflow.Status.PLAN_APPROVED
    workflow.save(update_fields=["plan", "status", "updated_at"])

    return Response(TravelWorkflowSerializer(workflow).data)


@api_view(["GET"])
def workflow_detail(_request, workflow_id: int):
    workflow = get_object_or_404(TravelWorkflow, id=workflow_id)
    return Response(TravelWorkflowSerializer(workflow).data)