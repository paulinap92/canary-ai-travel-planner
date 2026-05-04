"""Travel analyzer service implementations for OpenAI and Ollama models.

This module provides concrete implementations of the `AnalyzerService`
interface for travel-oriented article analysis using large language models
(LLMs).

Implemented analyzers:
    - GPTTextAnalyzerService:
        Uses the OpenAI API to generate structured travel summaries.

    - OllamaTextAnalyzerService:
        Uses a local or remote Ollama-compatible HTTP endpoint to generate
        structured travel summaries.

Both implementations expect the model response to follow a section-based
format that can be parsed into a `TravelSummaryOutput`.

Expected LLM output structure:

    ### Destination focus
    Short travel-focused summary

    ### Relevant highlights
    - Highlight one
    - Highlight two

    ### Important places
    - Place one
    - Place two

    ### Practical tips
    - Tip one
    - Tip two

    ### Warnings or limitations
    - Warning one
    - Warning two

Typical use cases:
    - Destination briefing.
    - Travel blog analysis.
    - Extracting itinerary-relevant guidance.
    - Comparing output quality across LLM providers.
"""

from dataclasses import dataclass

import httpx
from openai import OpenAI
try:
    from typing import override
except ImportError:
    from typing_extensions import override

from apps.travel_agent.services.custom_agent.analyzer.base import AnalyzerService
from apps.travel_agent.services.custom_agent.analyzer.model import TravelCategories, TravelSummaryOutput
from apps.travel_agent.services.custom_agent.loader.model import LLMModelParams


@dataclass(init=True, repr=False, eq=False, frozen=False)
class GPTTextAnalyzerService(AnalyzerService[TravelSummaryOutput]):
    """Analyzes travel-related text using the OpenAI API.

    Sends source text and user travel context to an OpenAI model using the
    configuration defined in `LLMModelParams`. The model response is expected
    to follow a structured markdown-like format and is parsed into a
    `TravelSummaryOutput`.

    Attributes:
        client (OpenAI): OpenAI client instance.
        llm_model_params (LLMModelParams): Model configuration, prompts, and
            generation settings.
    """

    client: OpenAI
    llm_model_params: LLMModelParams

    @override
    def analyze(
        self,
        text: str,
        island: str,
        interests: str,
    ) -> TravelSummaryOutput:
        """Analyzes input text using an OpenAI model.

        Args:
            text (str): Input article or travel content to analyze.
            island (str): Target destination.
            interests (str): User preferences.

        Returns:
            TravelSummaryOutput: Parsed structured travel summary.

        Raises:
            IndexError: If the API response does not contain any choices.
            AttributeError: If the response structure is incomplete or
                unexpected.
        """
        response = self.client.chat.completions.create(
            model=self.llm_model_params.model,
            messages=[
                {
                    "role": "system",
                    "content": self.llm_model_params.prompts.system,
                },
                {
                    "role": "user",
                    "content": self.llm_model_params.prompts.user.format(
                        text=text,
                        island=island,
                        interests=interests,
                    ),
                },
            ],
            temperature=self.llm_model_params.temperature,
        )

        content = response.choices[0].message.content or "DEFAULT RESPONSE"
        return self._parse_response(content)

    def _parse_response(self, content: str) -> TravelSummaryOutput:
        """Parses raw model output into structured travel summary data.

        Missing sections do not raise an error. Empty strings or empty lists
        are used as fallback values.

        Args:
            content (str): Raw LLM response text.

        Returns:
            TravelSummaryOutput: Parsed structured travel summary.
        """
        blocks = self._split_blocks(content)

        categories = TravelCategories(
            destination_focus=blocks.get("Destination focus", ""),
            relevant_highlights=self._parse_list_block(
                blocks.get("Relevant highlights", "")
            ),
            important_places=self._parse_list_block(
                blocks.get("Important places", "")
            ),
            practical_tips=self._parse_list_block(
                blocks.get("Practical tips", "")
            ),
            warnings_or_limitations=self._parse_list_block(
                blocks.get("Warnings or limitations", "")
            ),
        )

        return TravelSummaryOutput(categories=categories)

    @staticmethod
    def _split_blocks(content: str) -> dict[str, str]:
        """Splits structured text into labeled sections.

        Lines starting with `###` are treated as section headers. All following
        lines are collected until the next section header.

        Args:
            content (str): Raw structured text returned by the model.

        Returns:
            dict[str, str]: Mapping of section labels to section content.
        """
        lines = content.splitlines()
        blocks: dict[str, str] = {}
        current_label = None
        buffer: list[str] = []

        for line in lines:
            if line.startswith("###"):
                if current_label:
                    blocks[current_label] = "\n".join(buffer).strip()
                current_label = line.replace("###", "").strip()
                buffer = []
            else:
                if current_label:
                    buffer.append(line)

        if current_label:
            blocks[current_label] = "\n".join(buffer).strip()

        return blocks

    @staticmethod
    def _parse_list_block(block: str) -> list[str]:
        """Extracts bullet-point items from a section.

        Args:
            block (str): Raw section content containing bullet points.

        Returns:
            list[str]: Cleaned bullet-point items.
        """
        return [
            line.strip("-").strip()
            for line in block.splitlines()
            if line.strip().startswith("-")
        ]


@dataclass(init=True, repr=False, eq=False, frozen=False)
class OllamaTextAnalyzerService(AnalyzerService[TravelSummaryOutput]):
    """Analyzes travel-related text using an Ollama-compatible HTTP API.

    Sends source text and user travel context to an Ollama endpoint, then
    parses the returned content into a `TravelSummaryOutput`.

    This implementation is useful for local models, offline experimentation,
    or comparing behavior across non-OpenAI LLM providers.

    Attributes:
        http_client (httpx.Client): HTTP client used for API calls.
        llm_model_params (LLMModelParams): Model configuration, prompts, and
            generation settings.
        base_url (str): Ollama API endpoint URL.

    Notes:
        Local models may produce inconsistent structure. Parsing may succeed
        while still returning empty fields if the model does not follow the
        expected response format.
    """

    http_client: httpx.Client
    llm_model_params: LLMModelParams
    base_url: str

    @override
    def analyze(
        self,
        text: str,
        island: str,
        interests: str,
    ) -> TravelSummaryOutput:
        """Analyzes input text using an Ollama API endpoint.

        Args:
            text (str): Input article or travel content to analyze.
            island (str): Target destination.
            interests (str): User preferences.

        Returns:
            TravelSummaryOutput: Parsed structured travel summary.

        Raises:
            RuntimeError: If the HTTP request fails or the server returns an
                error status.
        """
        payload = {
            "model": self.llm_model_params.model,
            "messages": [
                {
                    "role": "system",
                    "content": self.llm_model_params.prompts.system,
                },
                {
                    "role": "user",
                    "content": self.llm_model_params.prompts.user.format(
                        text=text,
                        island=island,
                        interests=interests,
                    ),
                },
            ],
            "temperature": self.llm_model_params.temperature,
            "stream": False,
        }

        try:
            response = self.http_client.post(
                self.base_url,
                json=payload,
                timeout=120.0,
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeError(f"Ollama API request failed: {exc}") from exc

        data = response.json()
        content = data.get("message", {}).get("content") or "DEFAULT RESPONSE"
        return self._parse_response(content)

    def _parse_response(self, content: str) -> TravelSummaryOutput:
        """Parses raw model output into structured travel summary data.

        Args:
            content (str): Raw text returned by the Ollama model.

        Returns:
            TravelSummaryOutput: Parsed structured travel summary.
        """
        blocks = self._split_blocks(content)

        categories = TravelCategories(
            destination_focus=blocks.get("Destination focus", ""),
            relevant_highlights=self._parse_list_block(
                blocks.get("Relevant highlights", "")
            ),
            important_places=self._parse_list_block(
                blocks.get("Important places", "")
            ),
            practical_tips=self._parse_list_block(
                blocks.get("Practical tips", "")
            ),
            warnings_or_limitations=self._parse_list_block(
                blocks.get("Warnings or limitations", "")
            ),
        )

        return TravelSummaryOutput(categories=categories)

    @staticmethod
    def _split_blocks(content: str) -> dict[str, str]:
        """Splits structured text into labeled sections.

        Args:
            content (str): Raw model output.

        Returns:
            dict[str, str]: Mapping of section labels to section content.
        """
        lines = content.splitlines()
        blocks: dict[str, str] = {}
        current_label = None
        buffer: list[str] = []

        for line in lines:
            if line.startswith("###"):
                if current_label:
                    blocks[current_label] = "\n".join(buffer).strip()
                current_label = line.replace("###", "").strip()
                buffer = []
            else:
                if current_label:
                    buffer.append(line)

        if current_label:
            blocks[current_label] = "\n".join(buffer).strip()

        return blocks

    @staticmethod
    def _parse_list_block(block: str) -> list[str]:
        """Extracts bullet-point items from a section.

        Args:
            block (str): Raw section content containing bullet points.

        Returns:
            list[str]: Cleaned bullet-point items.
        """
        return [
            line.strip("-").strip()
            for line in block.splitlines()
            if line.strip().startswith("-")
        ]