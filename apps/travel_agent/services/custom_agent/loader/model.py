"""
llm_params.py

Defines configuration models for LLM-based analyzers.

This module contains data classes used to configure language model behavior,
including prompt templates and generation parameters such as model name
and temperature.

These models are typically used as part of an analysis pipeline where
text is processed using LLMs (e.g., OpenAI, Ollama).
"""

from dataclasses import dataclass, field
from string import Formatter


@dataclass
class LLMAnalyzerPrompt:
    """Represents prompt templates used by an LLM analyzer.

    This class defines the system and user prompts that are sent to
    a language model during analysis.

    The `user` prompt is treated as a format template and may contain
    placeholders such as `{text}`, `{island}`, or `{interests}`.

    Attributes:
        system (str):
            Instruction given to the model to define its behavior,
            role, or constraints (e.g., "You are a helpful assistant...").

        user (str):
            Prompt template that will be formatted with input data.

    Example:
        >>> prompt = LLMAnalyzerPrompt(
        ...     system="You are a travel planning assistant.",
        ...     user=(
        ...         "Analyze the following article for a traveler interested "
        ...         "in {interests} on {island}.\\n\\n{text}"
        ...     )
        ... )
        >>> prompt.format_user_prompt(
        ...     text="Tenerife has many beaches.",
        ...     island="Tenerife",
        ...     interests="beaches"
        ... )
    """

    system: str
    user: str

    def format_user_prompt(self, **kwargs: str) -> str:
        """Formats the user prompt using the provided keyword arguments.

        The method validates that all placeholders defined in the prompt
        template are present in `kwargs`.

        Args:
            **kwargs (str):
                Values used to fill the placeholders in the prompt template.

        Returns:
            str:
                Formatted user prompt.

        Raises:
            ValueError:
                If one or more required placeholders are missing.
        """
        required_fields = {
            field_name
            for _, field_name, _, _ in Formatter().parse(self.user)
            if field_name is not None
        }

        missing_fields = required_fields - set(kwargs.keys())
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"Missing prompt format arguments: {missing}")

        return self.user.format(**kwargs)


@dataclass
class LLMModelParams:
    """Represents configuration parameters for an LLM request.

    This class groups together model configuration and prompt templates
    required to perform a text analysis using a language model.

    Attributes:
        model (str):
            Name or identifier of the language model
            (e.g., "gpt-4.1-mini", "phi3:mini").

        prompts (LLMAnalyzerPrompt):
            Prompt configuration used to construct the request.

        temperature (float, optional):
            Controls randomness in model output.
            Lower values (e.g., 0.2) produce more deterministic responses.
            Higher values (e.g., 0.8) increase creativity.
            Defaults to 0.7.

    Example:
        >>> params = LLMModelParams(
        ...     model="phi3:mini",
        ...     prompts=LLMAnalyzerPrompt(
        ...         system="You are a travel assistant.",
        ...         user="Analyze for {interests} on {island}:\\n{text}"
        ...     ),
        ...     temperature=0.0
        ... )
    """

    model: str
    prompts: LLMAnalyzerPrompt
    temperature: float = field(default=0.7)

    def __post_init__(self) -> None:
        """Validates model parameters after initialization.

        Raises:
            ValueError:
                If temperature is outside the valid range [0.0, 2.0].
        """
        if not (0.0 <= self.temperature <= 2.0):
            raise ValueError("Temperature must be between 0.0 and 2.0")