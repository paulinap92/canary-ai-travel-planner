"""
aggregator_service.py

Provides aggregation services for combining multiple structured travel
summaries into a single consolidated summary using large language models (LLMs).

This module contains concrete implementations of the `AggregatorService`
interface tailored for travel planning use cases.

Implemented aggregators:
    - GPTTravelAggregatorService:
        Uses the OpenAI API.

    - OllamaTravelAggregatorService:
        Uses an Ollama-compatible HTTP API.

Expected LLM output structure:

    ### Destination focus
    <short consolidated summary>

    ### Relevant highlights
    - <highlight 1>
    - <highlight 2>

    ### Important places
    - <place 1>
    - <place 2>

    ### Practical tips
    - <tip 1>
    - <tip 2>

    ### Warnings or limitations
    - <warning 1>
    - <warning 2>
"""

from dataclasses import dataclass
try:
    from typing import override
except ImportError:
    from typing_extensions import override

import httpx
from openai import OpenAI

from apps.travel_agent.services.custom_agent.analyzer.base import AggregatorService
from apps.travel_agent.services.custom_agent.analyzer.model import TravelCategories, TravelSummaryOutput
from apps.travel_agent.services.custom_agent.loader.model import LLMModelParams


@dataclass(init=True, repr=False, eq=False, frozen=False)
class GPTTravelAggregatorService(AggregatorService[TravelSummaryOutput]):
    """Aggregates multiple travel summaries using the OpenAI API.

    Sends structured summaries to an LLM and combines them into a single
    coherent travel briefing.

    Attributes:
        client (OpenAI): OpenAI client instance.
        llm_model_params (LLMModelParams): Model configuration and prompts.
    """

    client: OpenAI
    llm_model_params: LLMModelParams

    @override
    def aggregate(
        self,
        summaries: list[TravelSummaryOutput],
        island: str,
        interests: str,
    ) -> TravelSummaryOutput:
        """Combines multiple summaries into a single structured output.

        Args:
            summaries (list[TravelSummaryOutput]): Input summaries.
            island (str): Target destination.
            interests (str): User preferences.

        Returns:
            TravelSummaryOutput: Aggregated summary.

        Raises:
            ValueError: If `summaries` is empty.
        """
        if not summaries:
            raise ValueError("Cannot aggregate an empty list of summaries")

        combined_text = self._summaries_to_text(summaries)

        response = self.client.chat.completions.create(
            model=self.llm_model_params.model,
            messages=[
                {
                    "role": "system",
                    "content": self.llm_model_params.prompts.system,
                },
                {
                    "role": "user",
                    "content": self.llm_model_params.prompts.format_user_prompt(
                        text=combined_text,
                        island=island,
                        interests=interests,
                    ),
                },
            ],
            temperature=self.llm_model_params.temperature,
        )

        content = response.choices[0].message.content or "DEFAULT RESPONSE"
        return self._parse_response(content)

    @staticmethod
    def _summaries_to_text(summaries: list[TravelSummaryOutput]) -> str:
        """Serializes summaries into a single text block for the LLM.

        Args:
            summaries (list[TravelSummaryOutput]): Input summaries.

        Returns:
            str: Combined textual representation.
        """
        return "\n\n".join(
            f"Summary {index + 1}:\n{summary}"
            for index, summary in enumerate(summaries)
        )

    def _parse_response(self, content: str) -> TravelSummaryOutput:
        """Parses LLM output into a structured summary.

        Args:
            content (str): Raw model response.

        Returns:
            TravelSummaryOutput: Parsed summary object.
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
        """Splits LLM output into labeled sections.

        Args:
            content (str): Raw model response.

        Returns:
            dict[str, str]: Mapping of section names to content.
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
        """Extracts bullet points from a text block.

        Args:
            block (str): Raw section content.

        Returns:
            list[str]: Parsed list items.
        """
        return [
            line.strip("-").strip()
            for line in block.splitlines()
            if line.strip().startswith("-")
        ]


@dataclass(init=True, repr=False, eq=False, frozen=False)
class OllamaTravelAggregatorService(AggregatorService[TravelSummaryOutput]):
    """Aggregates multiple travel summaries using an Ollama-compatible API.

    Works similarly to `GPTTravelAggregatorService`, but communicates with
    a local or remote Ollama endpoint via HTTP.

    Attributes:
        http_client (httpx.Client): HTTP client for API calls.
        llm_model_params (LLMModelParams): Model configuration and prompts.
        base_url (str): Ollama API endpoint.
    """

    http_client: httpx.Client
    llm_model_params: LLMModelParams
    base_url: str

    @override
    def aggregate(
        self,
        summaries: list[TravelSummaryOutput],
        island: str,
        interests: str,
    ) -> TravelSummaryOutput:
        """Combines multiple summaries into a single structured output.

        Args:
            summaries (list[TravelSummaryOutput]): Input summaries.
            island (str): Target destination.
            interests (str): User preferences.

        Returns:
            TravelSummaryOutput: Aggregated summary.

        Raises:
            ValueError: If `summaries` is empty.
            RuntimeError: If the Ollama API request fails.
        """
        if not summaries:
            raise ValueError("Cannot aggregate an empty list of summaries")

        combined_text = self._summaries_to_text(summaries)

        payload = {
            "model": self.llm_model_params.model,
            "messages": [
                {
                    "role": "system",
                    "content": self.llm_model_params.prompts.system,
                },
                {
                    "role": "user",
                    "content": self.llm_model_params.prompts.format_user_prompt(
                        text=combined_text,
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

    @staticmethod
    def _summaries_to_text(summaries: list[TravelSummaryOutput]) -> str:
        """Serializes summaries into a single text block for the LLM.

        Args:
            summaries (list[TravelSummaryOutput]): Input summaries.

        Returns:
            str: Combined textual representation.
        """
        return "\n\n".join(
            f"Summary {index + 1}:\n{summary}"
            for index, summary in enumerate(summaries)
        )

    def _parse_response(self, content: str) -> TravelSummaryOutput:
        """Parses LLM output into a structured summary.

        Args:
            content (str): Raw model response.

        Returns:
            TravelSummaryOutput: Parsed summary object.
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
        """Splits LLM output into labeled sections.

        Args:
            content (str): Raw model response.

        Returns:
            dict[str, str]: Mapping of section names to content.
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
        """Extracts bullet points from a text block.

        Args:
            block (str): Raw section content.

        Returns:
            list[str]: Parsed list items.
        """
        return [
            line.strip("-").strip()
            for line in block.splitlines()
            if line.strip().startswith("-")
        ]