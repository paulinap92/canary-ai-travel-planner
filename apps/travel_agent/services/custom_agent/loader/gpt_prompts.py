"""
prompt_loader.py

Utility for loading LLM prompts from a YAML configuration file.

This module provides a function to read and validate prompt definitions
used by text analyzers. Prompts are expected to be defined under a
specific key (e.g., "gpt_analyzer") and must include both "system"
and "user" fields.

Typical use case:
    - Externalizing prompt configuration
    - Allowing easy modification without changing code
    - Supporting multiple prompt profiles for different analyzers
"""

from pathlib import Path
from typing import Any, Dict

import yaml

from apps.travel_agent.services.custom_agent.loader.model import LLMAnalyzerPrompt


def load_prompts(path: str = "prompts.yaml") -> LLMAnalyzerPrompt:
    """Loads LLM prompts from a YAML file.

    The function reads a YAML configuration file and extracts the prompt
    definition for the GPT analyzer. It validates that the required fields
    are present and returns a structured `LLMAnalyzerPrompt` object.

    Expected YAML structure:

        gpt_analyzer:
          system: "System prompt text"
          user: "User prompt with {text} placeholder"

    Args:
        path (str):
            Path to the YAML file containing prompt definitions.
            Defaults to "prompts.yaml".

    Returns:
        LLMAnalyzerPrompt:
            Object containing the system and user prompts.

    Raises:
        FileNotFoundError:
            If the YAML file does not exist.

        ValueError:
            If the YAML structure is invalid or required fields are missing.

        yaml.YAMLError:
            If the file cannot be parsed as valid YAML.

    Example:
        >>> prompts = load_prompts("prompts.yaml")
        >>> prompts.system
        "You are a helpful assistant..."
    """
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"Prompt file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        try:
            raw_data: Dict[str, Any] = yaml.safe_load(file)
        except yaml.YAMLError as exc:
            raise ValueError(f"Invalid YAML format: {exc}") from exc

    if not isinstance(raw_data, dict):
        raise ValueError("YAML root must be a dictionary")

    gpt = raw_data.get("gpt_analyzer")

    if not isinstance(gpt, dict):
        raise ValueError("Missing or invalid 'gpt_analyzer' section")

    system = gpt.get("system")
    user = gpt.get("user")

    if not isinstance(system, str) or not isinstance(user, str):
        raise ValueError(
            "'gpt_analyzer' must contain 'system' and 'user' fields of type string"
        )

    return LLMAnalyzerPrompt(
        system=system,
        user=user,
    )