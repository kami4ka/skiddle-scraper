"""Configuration settings for Skiddle scraper."""

# Base URLs
BASE_URL = "https://www.skiddle.com"

# Category URLs for pagination
CATEGORY_URLS = {
    "clubs": "/clubs/all/",
    "gigs": "/gigs/all/",
    "festivals": "/festivals/cities/all/",
    "whats-on": "/whats-on/all/",
    "comedy": "/comedy/all/",
    "theatre": "/theatre/all/",
}

# Default category to scrape
DEFAULT_CATEGORY = "clubs"

# Default output path
DEFAULT_OUTPUT_PATH = "output/skiddle_events.csv"

# ScrapingAnt API endpoint
SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"

# CSS selectors for event data extraction
SELECTORS = {
    # Event card link pattern (contains event ID in URL)
    "event_link_pattern": r"/whats-on/[^/]+/[^/]+/[^/]+/\d+/",

    # Event card container (using partial class match)
    "event_card": "[class*='eventCard__']",

    # Age restriction badge
    "age_restriction": "[class*='eventCardMinAge']",

    # Event title
    "event_title": "[class*='eventCardTitle']",

    # Date container
    "event_date": "[class*='eventCardInfoLineDate']",

    # Time container
    "event_time": "[class*='eventCardInfoLineTime']",

    # Venue
    "event_venue": "[class*='eventCardInfoLineVenue']",

    # Image
    "event_image": "[class*='eventCardImage']",

    # Show More Events button
    "show_more_button": "button:has-text('Show More Events')",
}

# Request settings
REQUEST_TIMEOUT = 60
BROWSER_RENDERING = True
