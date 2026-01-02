#!/usr/bin/env python3
"""CLI entry point for Skiddle scraper."""

import argparse
import os
import sys

from config import DEFAULT_OUTPUT_PATH, CATEGORY_URLS
from scraper import SkiddleScraper


def main():
    parser = argparse.ArgumentParser(
        description="Scrape event listings from Skiddle.com"
    )

    parser.add_argument(
        "--pages",
        type=int,
        default=2,
        help="Number of categories to scrape (default: 2)",
    )

    parser.add_argument(
        "--category",
        type=str,
        choices=list(CATEGORY_URLS.keys()),
        help="Scrape a specific category only",
    )

    parser.add_argument(
        "--all-categories",
        action="store_true",
        help="Scrape all available categories",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Output CSV file path (default: {DEFAULT_OUTPUT_PATH})",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Also export to JSON format",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    parser.add_argument(
        "--api-key",
        type=str,
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )

    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="List available categories and exit",
    )

    args = parser.parse_args()

    # Handle list categories
    if args.list_categories:
        print("Available categories:")
        for cat, url in CATEGORY_URLS.items():
            print(f"  - {cat}: {url}")
        return 0

    # Get API key
    api_key = args.api_key or os.environ.get("SCRAPINGANT_API_KEY")
    if not api_key:
        print("Error: ScrapingAnt API key is required.")
        print("Set SCRAPINGANT_API_KEY environment variable or use --api-key option.")
        return 1

    # Initialize scraper
    scraper = SkiddleScraper(api_key=api_key, verbose=args.verbose)

    # Determine scraping mode
    if args.category:
        if args.verbose:
            print(f"Scraping category: {args.category}")
        count = scraper.scrape_category(args.category)
    elif args.all_categories:
        if args.verbose:
            print(f"Scraping all {len(CATEGORY_URLS)} categories...")
        count = scraper.scrape_multiple_categories(limit=len(CATEGORY_URLS))
    else:
        if args.verbose:
            print(f"Scraping {args.pages} categories...")
        count = scraper.scrape_multiple_categories(limit=args.pages)

    # Export results
    collection = scraper.get_collection()

    if len(collection) == 0:
        print("No events found. Check your API key and network connection.")
        return 1

    # Ensure output directory exists
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    # Export to CSV
    collection.to_csv(args.output)
    print(f"Exported {len(collection)} events to {args.output}")

    # Optionally export to JSON
    if args.json:
        json_path = args.output.rsplit(".", 1)[0] + ".json"
        collection.to_json(json_path)
        print(f"Exported {len(collection)} events to {json_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
