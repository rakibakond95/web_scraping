#!/usr/bin/env python3
"""
Example: Scraping Quotes from quotes.toscrape.com
This demonstrates pagination with page parameters and JSON export.
"""

import json
import sys
import asyncio
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from universal_scraper import UniversalScraper, ScrapingConfig

def scrape_quotes():
    """
    Scrape quotes from quotes.toscrape.com
    
    This example demonstrates:
    - Page parameter pagination (?page=1, ?page=2, etc.)
    - Multiple items per page extraction
    - JSON export format
    - Text cleaning and normalization
    """
    
    # Define schema for quote data
    schema = {
        "text": {
            "selector": ".text::text",  # Quote text
            "type": "text"
        },
        "author": {
            "selector": ".author::text",  # Author name
            "type": "text"
        },
        "tags": {
            "selector": ".tag::text",  # Tags (will be extracted as list)
            "type": "list"  # Multiple tags per quote
        }
    }
    
    # Configure pagination using page parameters
    pagination = {
        "type": "page_param",  # Use URL parameter pagination
        "page_param": "page",  # Parameter name (?page=1)
        "item_selector": ".quote"  # Each quote container
    }
    
    config = ScrapingConfig(
        urls=["http://quotes.toscrape.com/"],
        mode="static",
        output_format="json",
        output_file="quotes_data.json",
        schema=schema,
        pagination=pagination,
        max_pages=10,  # Scrape first 10 pages
        rate_limit=1.5,
        respect_robots=True
    )
    
    scraper = UniversalScraper(config)
    
    print("💬 Starting to scrape quotes from quotes.toscrape.com...")
    print(f"📊 Fields: {list(schema.keys())}")
    print(f"📄 Output: {config.output_file}\n")
    
    asyncio.run(scraper.scrape())
    
    print(f"\n✅ Done! Check {config.output_file}")

if __name__ == "__main__":
    scrape_quotes()


