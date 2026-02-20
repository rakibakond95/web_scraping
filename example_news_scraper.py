#!/usr/bin/env python3
"""
Example: Scraping News Articles (Dynamic/JS-heavy site)
This demonstrates dynamic scraping with Playwright for JavaScript-rendered content.
"""

import json
import sys
import asyncio
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from universal_scraper import UniversalScraper, ScrapingConfig

def scrape_news():
    """
    Example for scraping a news site that requires JavaScript
    
    This example demonstrates:
    - Dynamic mode with Playwright
    - Handling JavaScript-rendered content
    - Date parsing
    - Infinite scroll (if needed)
    - Excel export
    """
    
    # Example schema for news articles
    # Note: Selectors are examples - adjust based on actual site structure
    schema = {
        "headline": {
            "selector": "h1.article-headline::text",
            "type": "text"
        },
        "author": {
            "selector": ".author-name::text",
            "type": "text",
            "default": "Unknown"
        },
        "date": {
            "selector": ".article-date::attr(datetime)",
            "type": "date"  # Automatically parses dates
        },
        "content": {
            "selector": ".article-body p::text",
            "type": "list"  # Multiple paragraphs
        },
        "category": {
            "selector": ".article-category::text",
            "type": "text"
        }
    }
    
    # For sites with infinite scroll
    pagination = {
        "type": "infinite_scroll",
        "infinite_scroll": {
            "max_scrolls": 5,
            "scroll_delay": 2000,  # Wait 2 seconds between scrolls
            "wait_for_selector": ".article-item"  # Wait for new items to load
        },
        "item_selector": ".article-item"
    }
    
    # Alternative: Next button pagination
    # pagination = {
    #     "type": "next",
    #     "next_page_selector": "a.next-page",
    #     "item_selector": ".article-item"
    # }
    
    config = ScrapingConfig(
        urls=["https://example-news-site.com"],  # Replace with actual URL
        mode="dynamic",  # Use Playwright for JS rendering
        output_format="excel",
        output_file="news_articles.xlsx",
        schema=schema,
        pagination=pagination,
        max_pages=20,
        rate_limit=1.0,
        headless=True,  # Run browser in background
        timeout=60,  # Longer timeout for dynamic content
        screenshot_on_error=True  # Save screenshot if error occurs
    )
    
    scraper = UniversalScraper(config)
    
    print("📰 Starting to scrape news articles...")
    print(f"🌐 Mode: Dynamic (Playwright)")
    print(f"📊 Fields: {list(schema.keys())}")
    print(f"📄 Output: {config.output_file}\n")
    
    asyncio.run(scraper.scrape())
    
    print(f"\n✅ Complete! Check {config.output_file}")

if __name__ == "__main__":
    scrape_news()


