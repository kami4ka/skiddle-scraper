"""Utility functions for Skiddle scraper."""

import re
from typing import Optional
from urllib.parse import urljoin

from config import BASE_URL


def normalize_url(url: str) -> str:
    """Normalize a URL to absolute form."""
    if not url:
        return ""

    if url.startswith("http"):
        return url

    return urljoin(BASE_URL, url)


def extract_event_id(url: str) -> Optional[str]:
    """Extract event ID from Skiddle event URL."""
    if not url:
        return None

    match = re.search(r"/(\d+)/?$", url)
    return match.group(1) if match else None


def clean_text(text: str) -> str:
    """Clean and normalize text content."""
    if not text:
        return ""

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_age_restriction(text: str) -> Optional[str]:
    """Parse age restriction from text (e.g., '18+', '14+')."""
    if not text:
        return None

    # Look for age patterns like "18+", "14+", etc.
    match = re.search(r"(\d+)\s*\+", text)
    return f"{match.group(1)}+" if match else None


def format_venue_city(venue_text: str, url: str = "") -> tuple:
    """
    Split venue text into venue name and city.
    Returns (venue, city) tuple.
    """
    if not venue_text:
        return ("", "")

    venue_text = clean_text(venue_text)

    # Check if city is included after comma
    if ", " in venue_text:
        parts = venue_text.rsplit(", ", 1)
        return (parts[0], parts[1] if len(parts) > 1 else "")

    # Try to extract city from URL
    city = ""
    if url:
        match = re.search(r"/whats-on/([^/]+)/", url)
        if match:
            city = match.group(1).replace("-", " ").title()

    return (venue_text, city)


def is_valid_event_url(url: str) -> bool:
    """Check if URL is a valid Skiddle event URL."""
    if not url:
        return False

    # Event URLs should match pattern: /whats-on/{city}/{venue}/{event-name}/{event-id}/
    pattern = r"/whats-on/[^/]+/[^/]+/[^/]+/\d+/?$"
    return bool(re.search(pattern, url))
