# Canary AI Travel Planner

AI-powered travel planning application for the Canary Islands built with Django, Streamlit, and LLM workflows.

The system analyzes travel articles, generates structured summaries, aggregates information, and creates personalized travel plans based on user preferences, weather conditions, and real locations.

---

# Features

* AI-generated travel article summaries
* Multi-step LLM workflow
* Personalized travel itinerary generation
* Weather integration using Open-Meteo API
* Places recommendations using Geoapify API
* Human-in-the-loop summary approval
* Django REST API backend
* Streamlit frontend
* YAML-based prompt management
* Workflow persistence with SQLite

---

# Architecture

```text
custom_agent_django_mvp/
├── apps/
│   └── travel_agent/
│       ├── clients/
│       │   ├── geoapify_client.py
│       │   └── open_meteo_client.py
│       ├── constants/
│       │   └── locations.py
│       ├── services/
│       │   ├── custom_agent/
│       │   │   ├── analyzer/
│       │   │   │   ├── base.py
│       │   │   │   ├── summary_service.py
│       │   │   │   ├── aggregator_service.py
│       │   │   │   ├── planner_service.py
│       │   │   │   └── model.py
│       │   │   ├── loader/
│       │   │   │   ├── gpt_prompts.py
│       │   │   │   └── model.py
│       │   │   └── scrapper/
│       │   ├── geo_service.py
│       │   ├── places_service.py
│       │   ├── weather_service.py
│       │   └── workflow.py
│       ├── models.py
│       ├── serializers.py
│       ├── urls.py
│       └── views.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── prompts/
│   ├── prompts_travel_article.yaml
│   ├── prompts_travel_aggregator.yaml
│   └── prompts_travel_planner.yaml
├── manage.py
├── streamlit_app.py
├── pyproject.toml
└── README.md
```

> Note: Development artifacts such as `.venv/`, `.idea/`, `__pycache__/`, `.env`, and local SQLite files are excluded from the repository.

---

# Workflow

1. User provides:

   * destination island
   * interests
   * travel article URLs

2. The system:

   * scrapes article content
   * generates AI summaries
   * aggregates relevant information
   * waits for user approval

3. After approval:

   * weather data is fetched
   * places are retrieved from Geoapify
   * the LLM generates a complete travel plan

---

# Tech Stack

* Python 3.13
* Django
* Django REST Framework
* Streamlit
* OpenAI API
* Poetry
* SQLite
* Open-Meteo API
* Geoapify API

---

# Setup

## 1. Clone repository

```bash
git clone https://github.com/your-username/canary-ai-travel-planner.git
cd canary-ai-travel-planner
```

---

## 2. Install dependencies

```bash
poetry install
```

---

## 3. Activate virtual environment

```bash
poetry shell
```

---

## 4. Configure environment variables

Create `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini
GEOAPIFY_API_KEY=your_geoapify_api_key
```

---

## 5. Run migrations

```bash
python manage.py migrate
```

---

## 6. Start Django server

```bash
python manage.py runserver
```

---

## 7. Start Streamlit frontend

Open another terminal:

```bash
poetry shell
streamlit run streamlit_app.py
```

---

# Example API Endpoints

## Generate summaries

```http
POST /api/agent/summaries/
```

---

## Approve summary

```http
POST /api/agent/workflows/{id}/approve-summary/
```

---

## Generate travel plan

```http
POST /api/agent/workflows/{id}/plan/
```

---

# Example Use Cases

* AI travel assistant
* Personalized itinerary planning
* Travel article analysis
* LLM workflow orchestration
* Tourism recommendation systems

---

# Future Improvements

# Future Improvements

- Improve prompt engineering for article summarization, aggregation, and itinerary generation.
- Add Ollama testing as an alternative local LLM backend.
- Compare outputs from different AI models to evaluate quality, structure, and reliability.
- Expand the human-in-the-loop flow with summary refinement and custom user instructions.
- Improve the Streamlit UI for a clearer, more product-like demo experience.
- Add interactive map support for generated places and itinerary points.
- Add unit tests for services, API views, prompt loading, and response parsing.
- Improve error handling for external APIs such as Open-Meteo and Geoapify.
- Add Docker support for easier local setup and deployment.
- Improve database structure for storing workflows, generated plans, feedback, and future analytics.

---

# Author

Paulina
Automation & Robotics Engineer
AI / Machine Learning / Computer Vision
