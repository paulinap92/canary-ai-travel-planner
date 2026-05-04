"""Utilities for fetching and extracting readable text from web pages.

This module provides a helper function for downloading an HTML page and
extracting the main textual content from it.

The function is designed for lightweight text ingestion pipelines, such as:
    - article summarization,
    - LLM preprocessing,
    - content analysis,
    - simple scraping tasks.

The implementation uses `httpx` to perform the HTTP request and
`BeautifulSoup` to parse and clean the HTML.

The extraction strategy is intentionally heuristic:
    1. Download the page.
    2. Remove tags that usually do not contain meaningful article text.
    3. Prefer the `<article>` tag when available.
    4. Fall back to `<body>` or the whole parsed document.
    5. Extract text primarily from paragraph (`<p>`) elements.
    6. If no paragraphs are found, extract all text from the selected root.

This approach is simple and effective for many pages, but it is not
guaranteed to work perfectly for all websites, especially highly dynamic
or JavaScript-rendered pages.
"""

from typing import cast

import httpx
from bs4 import BeautifulSoup, Tag


def fetch_page_text(url: str) -> str | None:
    """Fetches a web page and extracts its readable text content.

    The function sends an HTTP GET request to the provided URL, parses the
    returned HTML, removes non-content elements, and extracts visible text.

    Extraction logic:
        - A browser-like `User-Agent` header is used to reduce the chance
          of the request being blocked by the target server.
        - Tags that usually do not contribute meaningful article text
          (for example scripts, styles, navigation, or images) are removed.
        - If an `<article>` element exists, it is treated as the primary
          content container.
        - Otherwise, the function falls back to the `<body>` tag or,
          as a last resort, the full parsed document.
        - Paragraphs (`<p>`) are preferred because they usually represent
          the cleanest readable text.
        - If no paragraphs are found, all text from the selected content
          root is extracted.

    Args:
        url (str):
            The target page URL.

    Returns:
        str | None:
            Extracted page text if successful and non-empty, otherwise `None`.

    Notes:
        This function is best suited for static or mostly static HTML pages.
        It may return incomplete or poor results for:
            - JavaScript-heavy websites,
            - pages requiring authentication,
            - anti-bot protected websites,
            - pages with unusual HTML structure.

        The function currently catches all exceptions and returns `None`.
        This makes it easy to use in pipelines, but it can hide the exact
        cause of failures if detailed error handling is needed.

    Example:
        >>> text = fetch_page_text("https://example.com/article")
        >>> if text:
        ...     print(text[:200])

    Raises:
        This function does not propagate exceptions directly. Any exception
        raised during downloading or parsing is caught internally, and the
        function returns `None` instead.
    """
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/114.0.0.0 Safari/537.36"
            )
        }

        response = httpx.get(url, headers=headers, timeout=10.0)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(
            ["script", "style", "img", "input", "noscript", "footer", "nav", "aside"]
        ):
            tag.decompose()

        content_root = cast(Tag, soup.find("article") or soup.body or soup)

        paragraphs = content_root.find_all("p")
        if paragraphs:
            text = "\n".join(
                p.get_text(strip=True)
                for p in paragraphs
                if p.get_text(strip=True)
            )
        else:
            text = content_root.get_text(separator="\n", strip=True)

        return text if text else None

    except Exception as exc:
        print(f"Error fetching page: {exc}")
        return None