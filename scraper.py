"""Main scraper class for Skiddle events."""

import re
import time
from typing import List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from config import (
    BASE_URL,
    CATEGORY_URLS,
    DEFAULT_CATEGORY,
    SCRAPINGANT_API_URL,
    SELECTORS,
    REQUEST_TIMEOUT,
    BROWSER_RENDERING,
)
from models import Event, EventCollection
from utils import (
    normalize_url,
    clean_text,
    parse_age_restriction,
    is_valid_event_url,
)


class SkiddleScraper:
    """Scraper for Skiddle event listings."""

    def __init__(self, api_key: str, verbose: bool = False):
        """
        Initialize the scraper.

        Args:
            api_key: ScrapingAnt API key
            verbose: Enable verbose output
        """
        self.api_key = api_key
        self.verbose = verbose
        self.collection = EventCollection()

    def _log(self, message: str) -> None:
        """Print message if verbose mode is enabled."""
        if self.verbose:
            print(message)

    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a page using ScrapingAnt API.

        Args:
            url: URL to fetch

        Returns:
            HTML content or None if failed
        """
        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": str(BROWSER_RENDERING).lower(),
        }

        self._log(f"Fetching: {url}")

        try:
            response = requests.get(
                SCRAPINGANT_API_URL,
                params=params,
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self._log(f"Error fetching {url}: {e}")
            return None

    def _parse_event_cards(self, html: str, category: str = "") -> List[Event]:
        """
        Parse event cards from HTML content.

        Args:
            html: HTML content
            category: Category name for events

        Returns:
            List of parsed Event objects
        """
        soup = BeautifulSoup(html, "lxml")
        events = []

        # Find all links that match event URL pattern
        all_links = soup.find_all("a", href=True)
        event_links = [
            link for link in all_links
            if is_valid_event_url(link.get("href", ""))
        ]

        self._log(f"Found {len(event_links)} event cards")

        for link in event_links:
            try:
                event_data = self._extract_event_data(link, category)
                if event_data:
                    event = Event.from_parsed_data(event_data)
                    events.append(event)
            except Exception as e:
                self._log(f"Error parsing event card: {e}")
                continue

        return events

    def _extract_event_data(self, link_element, category: str = "") -> Optional[dict]:
        """
        Extract event data from a link element containing an event card.

        Args:
            link_element: BeautifulSoup link element
            category: Category name

        Returns:
            Dictionary of event data or None
        """
        href = link_element.get("href", "")
        if not href:
            return None

        event_url = normalize_url(href)

        # Find event card container
        card = link_element.find(class_=lambda c: c and "eventCard__" in c)
        if not card:
            # Card might be the direct child
            card = link_element

        # Extract age restriction
        age_elem = card.find(class_=lambda c: c and "eventCardMinAge" in c)
        age_restriction = None
        if age_elem:
            age_text = age_elem.get_text(strip=True)
            age_restriction = parse_age_restriction(age_text)

        # Extract title
        title_elem = card.find(class_=lambda c: c and "eventCardTitle" in c)
        event_title = ""
        if title_elem:
            event_title = clean_text(title_elem.get_text())
        else:
            # Fallback: get title from element's title attribute
            title_attr = title_elem.get("title") if title_elem else None
            if title_attr:
                event_title = clean_text(title_attr)

        # Extract date
        date_elem = card.find(class_=lambda c: c and "eventCardInfoLineDate" in c)
        date = ""
        if date_elem:
            # The date is usually in a nested span
            date_span = date_elem.find("span")
            if date_span:
                date = clean_text(date_span.get_text())
            else:
                date = clean_text(date_elem.get_text())

        # Extract time
        time_elem = card.find(class_=lambda c: c and "eventCardInfoLineTime" in c)
        event_time = ""
        if time_elem:
            # Time is in a span after the SVG icon
            time_span = time_elem.find("span")
            if time_span:
                event_time = clean_text(time_span.get_text())
            else:
                event_time = clean_text(time_elem.get_text())

        # Extract venue
        venue_elem = card.find(class_=lambda c: c and "eventCardInfoLineVenue" in c)
        venue = ""
        if venue_elem:
            venue = clean_text(venue_elem.get_text())

        # Extract image URL
        img_elem = card.find("img", class_=lambda c: c and "eventCardImage" in c)
        image_url = None
        if img_elem:
            image_url = img_elem.get("src", "")

        # Skip if no title found
        if not event_title:
            return None

        return {
            "event_url": event_url,
            "event_title": event_title,
            "date": date,
            "time": event_time,
            "venue": venue,
            "age_restriction": age_restriction,
            "image_url": image_url,
            "category": category,
        }

    def scrape_category(self, category: str = DEFAULT_CATEGORY) -> int:
        """
        Scrape events from a specific category.

        Args:
            category: Category key (e.g., 'clubs', 'gigs')

        Returns:
            Number of events found
        """
        if category not in CATEGORY_URLS:
            self._log(f"Unknown category: {category}")
            return 0

        url = urljoin(BASE_URL, CATEGORY_URLS[category])
        html = self._fetch_page(url)

        if not html:
            return 0

        events = self._parse_event_cards(html, category)
        added = self.collection.add_many(events)

        self._log(f"Added {added} events from {category} (total: {len(self.collection)})")
        return added

    def scrape_multiple_categories(self, categories: Optional[List[str]] = None, limit: int = 2) -> int:
        """
        Scrape events from multiple categories.

        Args:
            categories: List of category keys, or None for all
            limit: Maximum number of categories to scrape

        Returns:
            Total number of events found
        """
        if categories is None:
            categories = list(CATEGORY_URLS.keys())

        categories = categories[:limit]
        total = 0

        for category in categories:
            count = self.scrape_category(category)
            total += count

            # Small delay between requests
            if category != categories[-1]:
                time.sleep(1)

        return total

    def scrape_url(self, url: str, category: str = "") -> int:
        """
        Scrape events from a specific URL.

        Args:
            url: Full URL to scrape
            category: Category name for events

        Returns:
            Number of events found
        """
        html = self._fetch_page(url)

        if not html:
            return 0

        events = self._parse_event_cards(html, category)
        added = self.collection.add_many(events)

        self._log(f"Added {added} events from URL (total: {len(self.collection)})")
        return added

    def get_collection(self) -> EventCollection:
        """Get the event collection."""
        return self.collection

    def clear(self) -> None:
        """Clear the event collection."""
        self.collection = EventCollection()
