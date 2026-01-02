"""Data models for Skiddle scraper."""

import csv
import json
import re
from dataclasses import dataclass, field, asdict
from typing import Optional, List
from datetime import datetime


@dataclass
class Event:
    """Represents a single event from Skiddle."""

    event_id: str
    event_title: str
    date: str
    time: str
    venue: str
    city: str
    age_restriction: Optional[str]
    event_url: str
    image_url: Optional[str] = None
    category: str = ""
    scraped_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

    @classmethod
    def from_parsed_data(cls, data: dict) -> "Event":
        """Create an Event from parsed HTML data."""
        # Extract event ID from URL
        event_id = ""
        if data.get("event_url"):
            match = re.search(r"/(\d+)/?$", data["event_url"])
            if match:
                event_id = match.group(1)

        # Parse venue and city
        venue_full = data.get("venue", "")
        venue = venue_full
        city = ""

        if ", " in venue_full:
            parts = venue_full.rsplit(", ", 1)
            venue = parts[0]
            city = parts[1] if len(parts) > 1 else ""
        elif venue_full:
            # Try to extract city from URL
            url = data.get("event_url", "")
            match = re.search(r"/whats-on/([^/]+)/", url)
            if match:
                city = match.group(1).replace("-", " ").title()

        return cls(
            event_id=event_id,
            event_title=data.get("event_title", "").strip(),
            date=data.get("date", "").strip(),
            time=data.get("time", "").strip(),
            venue=venue.strip(),
            city=city.strip(),
            age_restriction=data.get("age_restriction"),
            event_url=data.get("event_url", ""),
            image_url=data.get("image_url"),
            category=data.get("category", ""),
        )

    def to_dict(self) -> dict:
        """Convert event to dictionary."""
        return asdict(self)


@dataclass
class EventCollection:
    """Collection of events with deduplication."""

    events: List[Event] = field(default_factory=list)
    _seen_ids: set = field(default_factory=set, repr=False)

    def add(self, event: Event) -> bool:
        """
        Add an event to the collection.
        Returns True if added, False if duplicate.
        """
        if event.event_id and event.event_id in self._seen_ids:
            return False

        if event.event_id:
            self._seen_ids.add(event.event_id)

        self.events.append(event)
        return True

    def add_many(self, events: List[Event]) -> int:
        """
        Add multiple events to the collection.
        Returns count of actually added events.
        """
        added = 0
        for event in events:
            if self.add(event):
                added += 1
        return added

    def __len__(self) -> int:
        return len(self.events)

    def __iter__(self):
        return iter(self.events)

    def to_csv(self, filepath: str) -> None:
        """Export events to CSV file."""
        if not self.events:
            return

        fieldnames = [
            "event_id",
            "event_title",
            "date",
            "time",
            "venue",
            "city",
            "age_restriction",
            "event_url",
            "image_url",
            "category",
            "scraped_at",
        ]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for event in self.events:
                writer.writerow(event.to_dict())

    def to_json(self, filepath: str) -> None:
        """Export events to JSON file."""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(
                [event.to_dict() for event in self.events],
                f,
                indent=2,
                ensure_ascii=False,
            )
