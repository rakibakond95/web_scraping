#!/usr/bin/env python3
"""
Example: Scraping Books from books.toscrape.com
This is a simple static site perfect for learning basic scraping concepts.
"""

import json
import subprocess
import sys
from pathlib import Path

# Import the universal scraper
sys.path.append(str(Path(__file__).parent))
from universal_scraper import UniversalScraper, ScrapingConfig

def scrape_books():
    """
    Scrape book data from books.toscrape.com
    
    This example demonstrates:
    - Basic static scraping
    - CSS selector usage
    - Price parsing
    - Pagination handling
    - CSV export
    """
    
    # Define the data schema - what fields to extract
    schema = {
        "title": {
            "selector": "h3 a::attr(title)",  # CSS selector with attribute extraction
            "type": "text"
        },
        "price": {
            "selector": ".price_color::text",  # Extract text from price element
            "type": "price"  # Automatically parses currency
        },
        "availability": {
            "selector": ".availability::text",
            "type": "text"
        },
        "rating": {
            "selector": ".star-rating::attr(class)",  # Get class attribute
            "type": "text",
            "regex": r"star-rating\s+(\w+)"  # Extract rating from class name
        },
        "description": {
            "selector": "article.product_pod p::text",
            "type": "text",
            "default": "No description"  # Default value if not found
        }
    }
    
    # Configure pagination - this site uses numbered pages
    pagination = {
        "type": "next",  # Use "next" button pagination
        "next_page_selector": "li.next a",  # CSS selector for next button
        "item_selector": "article.product_pod"  # Each book is in this container
    }
    
    # Create scraper configuration
    config = ScrapingConfig(
        urls=["http://books.toscrape.com/"],
        mode="static",  # This site doesn't need JavaScript
        output_format="csv",
        output_file="books_data.csv",
        schema=schema,
        pagination=pagination,
        max_pages=5,  # Limit to 5 pages for testing
        rate_limit=2.0,  # 2 requests per second
        respect_robots=True
    )
    
    # Create and run scraper
    scraper = UniversalScraper(config)
    
    print("🚀 Starting to scrape books from books.toscrape.com...")
    print(f"📊 Schema: {list(schema.keys())}")
    print(f"📄 Output: {config.output_file}")
    print(f"📑 Max pages: {config.max_pages}\n")
    
    import asyncio
    asyncio.run(scraper.scrape())
    
    print(f"\n✅ Scraping complete! Check {config.output_file}")

if __name__ == "__main__":
    scrape_books()


