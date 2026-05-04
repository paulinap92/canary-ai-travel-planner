"""
base.py

Defines abstract base interfaces for LLM-based analysis services.

This module provides two generic service abstractions used in multi-step
LLM pipelines:

    - AnalyzerService:
        Processes a single input text and returns a structured result.

    - AggregatorService:
        Combines multiple structured results into one consolidated output.

Typical pipeline usage:

    article text -> AnalyzerService -> TravelSummaryOutput
    multiple TravelSummaryOutput -> AggregatorService -> TravelSummaryOutput
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class AnalyzerService(Generic[T], ABC):
    """Base interface for single-text analysis services.

    Defines the contract for components that analyze one input text and
    produce a structured result.

    Type Args:
        T: Output type returned by the analyzer.

    Example:
        A travel article analyzer processes raw article text together with
        user context (e.g., destination and interests) and returns a
        `TravelSummaryOutput`.
    """

    @abstractmethod
    def analyze(self, text: str, island: str, interests: str) -> T:
        """Analyzes a single input text.

        Args:
            text (str): Source text to analyze.
            island (str): Target destination.
            interests (str): User preferences.

        Returns:
            T: Structured analysis result.
        """
        raise NotImplementedError


class AggregatorService(Generic[T], ABC):
    """Base interface for multi-result aggregation services.

    Defines the contract for components that merge multiple structured
    outputs into a single consolidated result.

    Type Args:
        T: Output type used for both input and output.

    Example:
        A travel summary aggregator combines several `TravelSummaryOutput`
        objects into one unified destination briefing.
    """

    @abstractmethod
    def aggregate(self, summaries: list[T], island: str, interests: str) -> T:
        """Aggregates multiple structured results.

        Args:
            summaries (list[T]): Input summaries to combine.
            island (str): Target destination.
            interests (str): User preferences.

        Returns:
            T: Aggregated structured result.
        """
        raise NotImplementedError