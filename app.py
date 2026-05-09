"""Streamlit UI for the Canary article-to-planner workflow.

This app provides a simple stateful interface for testing the Django-based
travel planning workflow.

Main flow:
    1. Select an island and interests.
    2. Generate article summaries from predefined and optional sources.
    3. Review and approve the aggregated summary.
    4. Generate a personalized travel plan.
    5. Review map, weather context, and final itinerary.
"""

import json
from datetime import date

import requests
import streamlit as st

from apps.travel_agent.constants.locations import CANARY_ISLANDS

API_BASE_URL = "http://127.0.0.1:8000/api/agent"

st.set_page_config(page_title="Custom Canary Agent", layout="wide")
st.title("Custom Canary Travel Planner")
st.caption("Articles → summary → approve → planner → approve final plan")


def init_state() -> None:
    """Initializes Streamlit session state values."""
    defaults = {
        "workflow": None,
        "workflow_id": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def post_json(url: str, payload: dict | None = None, timeout: int = 180) -> dict | None:
    """Sends a POST request to the Django API and returns JSON data.

    Args:
        url (str): API endpoint URL.
        payload (dict | None): Optional JSON payload.
        timeout (int): Request timeout in seconds.

    Returns:
        dict | None: Parsed JSON response, or `None` if the request fails.
    """
    try:
        response = requests.post(url, json=payload or {}, timeout=timeout)
    except requests.RequestException as exc:
        st.error(f"Could not connect to Django API: {exc}")
        return None

    if not response.ok:
        st.error(f"API error {response.status_code}")
        with st.expander("Show API details"):
            st.code(response.text[:5000])
        return None

    return response.json()


def show_list(title: str, items: list[str]) -> None:
    """Displays a titled bullet list.

    Args:
        title (str): Section title.
        items (list[str]): Items to display.
    """
    if items:
        st.markdown(f"**{title}**")
        for item in items:
            st.markdown(f"- {item}")


def show_summary(summary: dict) -> None:
    """Displays a structured travel summary.

    Args:
        summary (dict): Summary data returned by the API.
    """
    categories = summary.get("categories", summary)

    if categories.get("destination_focus"):
        st.markdown(categories["destination_focus"])

    show_list("Relevant highlights", categories.get("relevant_highlights", []))
    show_list("Important places", categories.get("important_places", []))
    show_list("Practical tips", categories.get("practical_tips", []))
    show_list("Warnings or limitations", categories.get("warnings_or_limitations", []))


def show_article_summaries(summaries: list[dict]) -> None:
    """Displays individual article summaries in expandable sections.

    Args:
        summaries (list[dict]): List of article summaries.
    """
    st.subheader("Article summaries")

    for i, summary in enumerate(summaries, 1):
        with st.expander(f"Article {i}", expanded=False):
            show_summary(summary)


def show_map(coordinates: dict) -> None:
    """Displays a map for the selected base location.

    Args:
        coordinates (dict): Coordinate data containing latitude/longitude.
    """
    if not coordinates:
        return

    lat = coordinates.get("lat") or coordinates.get("latitude")
    lon = coordinates.get("lon") or coordinates.get("longitude")

    if lat and lon:
        st.subheader("🗺️ Location")
        st.map([{"lat": lat, "lon": lon}])


def show_weather(weather: dict) -> None:
    """Displays weather summary and daily forecast preview.

    Args:
        weather (dict): Weather data returned by the API.
    """
    if not weather:
        return

    st.subheader("🌤️ Weather")

    summary = weather.get("summary")
    if summary:
        st.markdown(summary)

    for day in weather.get("daily", [])[:5]:
        st.markdown(
            f"**{day.get('date', '')}** — "
            f"{day.get('description', '')}, "
            f"{day.get('temperature', '')}°C"
        )


def show_plan(plan: dict) -> None:
    """Displays a generated day-by-day travel plan.

    Args:
        plan (dict): Travel plan returned by the API.
    """
    st.subheader(plan.get("title", "Travel plan"))

    if plan.get("overview"):
        st.markdown(plan["overview"])

    for day in plan.get("days", []):
        with st.container(border=True):
            st.markdown(f"### Day {day.get('day')}: {day.get('title')}")

            st.markdown(f"**Morning:** {day.get('morning')}")
            st.markdown(f"**Afternoon:** {day.get('afternoon')}")
            st.markdown(f"**Evening:** {day.get('evening')}")
            st.markdown(f"**Food:** {day.get('food_suggestion')}")
            st.markdown(f"**Weather:** {day.get('weather_note')}")

    col1, col2 = st.columns(2)

    with col1:
        show_list("Practical notes", plan.get("practical_notes", []))

    with col2:
        show_list("Weather notes", plan.get("weather_notes", []))


init_state()

with st.sidebar:
    st.header("Trip setup")

    island = st.selectbox("Island", list(CANARY_ISLANDS.keys()))
    island_config = CANARY_ISLANDS[island]

    interests = st.text_input("Interests", "beaches, food, viewpoints")

    st.markdown("**Default sources**")
    for url in island_config["default_urls"]:
        st.caption(url)

    extra_urls = st.text_area("Extra URLs (optional)").splitlines()
    urls = island_config["default_urls"] + [url for url in extra_urls if url]

    if st.button("Generate summaries", type="primary"):
        data = post_json(
            f"{API_BASE_URL}/summaries/",
            {"island": island, "interests": interests, "urls": urls},
        )

        if data:
            st.session_state.workflow = data
            st.session_state.workflow_id = data["id"]
            st.rerun()

    if st.button("Reset"):
        st.session_state.workflow = None
        st.session_state.workflow_id = None
        st.rerun()


workflow = st.session_state.workflow
workflow_id = st.session_state.workflow_id

if not workflow:
    st.warning("Generate summaries first.")
    st.stop()

st.info(f"Workflow #{workflow_id} | status: {workflow.get('status')}")

show_article_summaries(workflow.get("article_summaries", []))

st.divider()
st.subheader("Review summary")

summary_source = workflow.get("approved_summary") or workflow.get("aggregated_summary", {})
show_summary(summary_source)

col1, col2 = st.columns(2)

with col1:
    if st.button("✅ Approve summary"):
        data = post_json(
            f"{API_BASE_URL}/workflows/{workflow_id}/approve-summary/",
            {"approved_summary": summary_source},
        )
        if data:
            st.session_state.workflow = data
            st.rerun()

with col2:
    if st.button("🔄 Change input & regenerate"):
        st.session_state.workflow = None
        st.session_state.workflow_id = None
        st.rerun()

st.info("Future feature: refine summary with custom instructions")

if workflow.get("status") not in ["summary_approved", "plan_ready", "plan_approved"]:
    st.stop()

st.divider()
st.subheader("Generate plan")

base_place = st.selectbox(
    "Base place",
    CANARY_ISLANDS[workflow["island"]]["base_places"],
)

days = st.number_input("Days", 1, 14, 3)
budget = st.selectbox("Budget", ["low", "medium", "high"])
transport = st.selectbox("Transport", ["car", "public transport", "walking"])
use_start_date = st.checkbox("Use start date", value=True)

selected_start_date = None
if use_start_date:
    selected_start_date = st.date_input("Start date", value=date.today())

if st.button("Generate plan"):
    payload = {
        "days": int(days),
        "budget_level": budget,
        "transport_mode": transport,
        "base_place": base_place,
    }

    if selected_start_date:
        payload["start_date"] = selected_start_date.isoformat()

    data = post_json(
        f"{API_BASE_URL}/workflows/{workflow_id}/plan/",
        payload,
    )

    if data:
        st.session_state.workflow = data
        st.rerun()


if workflow.get("plan"):
    st.divider()

    show_map(workflow.get("coordinates"))
    show_weather(workflow.get("weather_data"))
    show_plan(workflow["plan"])

    if st.button("Approve final plan"):
        data = post_json(
            f"{API_BASE_URL}/workflows/{workflow_id}/approve-plan/"
        )
        if data:
            st.session_state.workflow = data
            st.rerun()