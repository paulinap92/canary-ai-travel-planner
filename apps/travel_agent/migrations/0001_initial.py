# Generated manually for the custom article-to-planner MVP.

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="TravelWorkflow",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("island", models.CharField(max_length=120)),
                ("interests", models.TextField()),
                ("urls", models.JSONField(blank=True, default=list)),
                ("article_summaries", models.JSONField(blank=True, default=list)),
                ("aggregated_summary", models.JSONField(blank=True, default=dict)),
                ("approved_summary", models.JSONField(blank=True, default=dict)),
                ("planner_input", models.JSONField(blank=True, default=dict)),
                ("coordinates", models.JSONField(blank=True, default=dict)),
                ("weather_data", models.JSONField(blank=True, default=dict)),
                ("places_data", models.JSONField(blank=True, default=list)),
                ("plan", models.JSONField(blank=True, default=dict)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("draft", "Draft"),
                            ("summary_ready", "Summary ready"),
                            ("summary_approved", "Summary approved"),
                            ("plan_ready", "Plan ready"),
                            ("plan_approved", "Plan approved"),
                        ],
                        default="draft",
                        max_length=32,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
    ]
