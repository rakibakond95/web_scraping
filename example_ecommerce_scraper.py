#!/usr/bin/env python3
"""
Example: Scraping E-commerce Product Data
This demonstrates complex product scraping with prices, reviews, and images.
"""

import json
import sys
import asyncio
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from universal_scraper import UniversalScraper, ScrapingConfig

def scrape_products():
    """
    Scrape product data from an e-commerce site
    
    This example demonstrates:
    - Complex schema with multiple data types
    - Price extraction and parsing
    - Rating extraction using regex
    - Image URL extraction
    - Deduplication by product ID
    - SQLite database export
    """
    
    schema = {
        "product_id": {
            "selector": ".product::attr(data-id)",
            "type": "text"
        },
        "name": {
            "selector": "h2.product-name::text",
            "type": "text"
        },
        "price": {
            "selector": ".price::text",
            "type": "price"  # Auto-parses currency
        },
        "original_price": {
            "selector": ".original-price::text",
            "type": "price"
        },
        "discount": {
            "selector": ".discount-badge::text",
            "type": "text",
            "regex": r"(\d+)%"  # Extract percentage
        },
        "rating": {
            "selector": ".rating::attr(class)",
            "type": "text",
            "regex": r"rating-(\d+)"  # Extract rating number
        },
        "review_count": {
            "selector": ".review-count::text",
            "type": "int"  # Convert to integer
        },
        "image_url": {
            "selector": ".product-image img::attr(src)",
            "type": "text"
        },
        "description": {
            "selector": ".product-description::text",
            "type": "text"
        },
        "in_stock": {
            "selector": ".stock-status::text",
            "type": "text",
            "default": "Unknown"
        },
        "categories": {
            "selector": ".breadcrumb a::text",
            "type": "list"  # Multiple category links
        }
    }
    
    pagination = {
        "type": "page_param",
        "page_param": "page",
        "item_selector": ".product-item"
    }
    
    config = ScrapingConfig(
        urls=["https://example-ecommerce.com/products"],  # Replace with actual URL
        mode="auto",  # Try static first, fallback to dynamic if needed
        output_format="sqlite",
        output_file="products.db",
        schema=schema,
        pagination=pagination,
        max_pages=50,
        rate_limit=1.0,
        concurrency=3,  # Scrape multiple pages concurrently
        respect_robots=True
    )
    
    scraper = UniversalScraper(config)
    
    # Enable deduplication by product_id
    scraper.data_pipeline.seen_hashes = set()  # Will use product_id for deduplication
    
    print("🛒 Starting to scrape e-commerce products...")
    print(f"📊 Fields: {list(schema.keys())}")
    print(f"💾 Output: SQLite database - {config.output_file}")
    print(f"⚡ Concurrency: {config.concurrency}\n")
    
    asyncio.run(scraper.scrape())
    
    print(f"\n✅ Complete! Data saved to {config.output_file}")
    print("💡 Query the database with: sqlite3 products.db 'SELECT * FROM scraped_data LIMIT 10;'")

if __name__ == "__main__":
    scrape_products()


