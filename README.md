# 🚀 Universal Web Scraper - Complete Learning Guide

## 📚 Table of Contents

1. [Introduction](#introduction)
2. [Quick Start](#quick-start)
3. [Architecture Overview](#architecture-overview)
4. [Core Concepts](#core-concepts)
5. [Usage Examples](#usage-examples)
6. [Configuration Guide](#configuration-guide)
7. [Advanced Features](#advanced-features)
8. [Best Practices](#best-practices)
9. [Troubleshooting](#troubleshooting)
10. [Learning Path](#learning-path)

---

## 🎯 Introduction

The **Universal Web Scraper** is a production-ready Python tool designed to handle 99% of real-world web scraping scenarios. It supports both static HTML scraping and dynamic JavaScript-rendered content, making it suitable for everything from simple blogs to complex Single Page Applications (SPAs).

### Key Features

- ✅ **Dual-Mode Engine**: Static (fast) and Dynamic (Playwright) modes
- ✅ **Auto-Detection**: Automatically switches to dynamic mode when JS is detected
- ✅ **Multiple Export Formats**: CSV, JSON, JSONL, Excel, SQLite, PostgreSQL, MongoDB
- ✅ **Smart Pagination**: Next buttons, page parameters, infinite scroll
- ✅ **Anti-Bot Handling**: Stealth mode, user-agent rotation, proxy support
- ✅ **Rate Limiting**: Respectful crawling with robots.txt support
- ✅ **Error Handling**: Retries, exponential backoff, screenshots on errors
- ✅ **Data Cleaning**: Automatic price parsing, date normalization, HTML stripping

---

## 🚀 Quick Start

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install Playwright browsers (for dynamic mode)
playwright install chromium
```

### Basic Usage

```bash
# Simple scraping with CLI
python universal_scraper.py \
  --url "http://books.toscrape.com/" \
  --mode static \
  --schema '{"title": {"selector": "h3 a::attr(title)", "type": "text"}, "price": {"selector": ".price_color::text", "type": "price"}}' \
  --output books.csv \
  --max-pages 5

# Using a config file
python universal_scraper.py --config config_example.yaml
```

### Python Script Usage

```python
from universal_scraper import UniversalScraper, ScrapingConfig

config = ScrapingConfig(
    urls=["http://books.toscrape.com/"],
    mode="static",
    schema={
        "title": {"selector": "h3 a::attr(title)", "type": "text"},
        "price": {"selector": ".price_color::text", "type": "price"}
    },
    output_file="books.csv"
)

scraper = UniversalScraper(config)
import asyncio
asyncio.run(scraper.scrape())
```

---

## 🏗️ Architecture Overview

### Component Structure

```
UniversalScraper (Main Orchestrator)
├── StaticEngine (requests + BeautifulSoup + parsel)
├── DynamicEngine (Playwright async)
├── DataPipeline (processing, deduplication, export)
├── RateLimiter (throttling with randomization)
├── ProxyManager (rotation and authentication)
├── RobotsTxtChecker (robots.txt compliance)
└── DataCleaner (text normalization, parsing)
```

### Data Flow

```
URL → Engine Selection → Fetch HTML → Parse with Schema → 
Data Cleaning → Deduplication → Export
```

### Mode Selection Logic

1. **Static Mode**: Uses `requests` + `BeautifulSoup` - Fast, lightweight
2. **Dynamic Mode**: Uses `Playwright` - Handles JavaScript, SPAs, infinite scroll
3. **Auto Mode**: Tries static first, detects JS requirements, falls back to dynamic

---

## 📖 Core Concepts

### 1. Schema Definition

The schema defines **what data to extract** and **how to extract it**:

```python
schema = {
    "field_name": {
        "selector": "CSS or XPath selector",
        "type": "text|int|float|price|date|list",
        "regex": "optional regex pattern",
        "default": "default value if not found"
    }
}
```

#### Selector Types

- **CSS Selectors**: `"h1.title::text"` - Extract text
- **CSS Attributes**: `"img::attr(src)"` - Extract attribute
- **XPath**: `"//div[@class='content']"` - XPath expressions
- **Multiple Elements**: Use `"type": "list"` to get all matches

#### Data Types

- `text`: Plain text (HTML stripped, whitespace normalized)
- `int`: Integer (extracts numbers only)
- `float`: Decimal number
- `price`: Currency parsing (removes symbols, handles commas)
- `date`: ISO format date (uses dateutil/pendulum)
- `list`: Multiple values (returns array)

### 2. Pagination Strategies

#### Next Button Pagination
```python
pagination = {
    "type": "next",
    "next_page_selector": "a.next-page",  # CSS selector
    "item_selector": ".product-item"  # Container for each item
}
```

#### Page Parameter Pagination
```python
pagination = {
    "type": "page_param",
    "page_param": "page",  # URL parameter name
    "item_selector": ".quote"
}
# Handles: ?page=1, ?page=2, etc.
```

#### Numbered Pages
```python
pagination = {
    "type": "numbered",
    "base_url": "https://site.com/articles",
    "item_selector": ".article"
}
# Handles: /articles/page/1/, /articles/page/2/, etc.
```

#### Infinite Scroll
```python
pagination = {
    "type": "infinite_scroll",
    "infinite_scroll": {
        "max_scrolls": 10,
        "scroll_delay": 2000,  # milliseconds
        "wait_for_selector": ".new-item"  # Wait for new content
    },
    "item_selector": ".item"
}
```

### 3. Rate Limiting

```python
config = ScrapingConfig(
    rate_limit=2.0,  # 2 requests per second
    # Randomization adds 20% variance (0.8x to 1.2x delay)
)
```

### 4. Proxy Configuration

```python
config = ScrapingConfig(
    proxies=[
        "http://proxy1.com:8080",
        "http://user:pass@proxy2.com:8080",
        "socks5://proxy3.com:1080"
    ]
)
```

### 5. Export Formats

- **CSV**: `output_format="csv"` - Spreadsheet compatible
- **JSON**: `output_format="json"` - Structured data
- **JSONL**: `output_format="jsonl"` - One JSON per line (streaming)
- **Excel**: `output_format="excel"` - .xlsx file
- **SQLite**: `output_format="sqlite"` - Local database
- **PostgreSQL/MongoDB**: Requires connection strings

---

## 💡 Usage Examples

### Example 1: Simple Static Scraping

```python
from universal_scraper import UniversalScraper, ScrapingConfig

config = ScrapingConfig(
    urls=["http://quotes.toscrape.com/"],
    mode="static",
    schema={
        "quote": {"selector": ".text::text", "type": "text"},
        "author": {"selector": ".author::text", "type": "text"}
    },
    output_file="quotes.json",
    max_pages=5
)

scraper = UniversalScraper(config)
import asyncio
asyncio.run(scraper.scrape())
```

### Example 2: E-commerce with Pagination

```python
config = ScrapingConfig(
    urls=["https://shop.example.com/products"],
    mode="auto",  # Auto-detect if JS needed
    schema={
        "name": {"selector": "h2.product-name::text", "type": "text"},
        "price": {"selector": ".price::text", "type": "price"},
        "rating": {
            "selector": ".rating::attr(class)",
            "type": "text",
            "regex": r"rating-(\d+)"
        }
    },
    pagination={
        "type": "page_param",
        "page_param": "page",
        "item_selector": ".product"
    },
    output_format="excel",
    output_file="products.xlsx",
    max_pages=50,
    rate_limit=1.0
)
```

### Example 3: Dynamic Site with Infinite Scroll

```python
config = ScrapingConfig(
    urls=["https://social-media.example.com/feed"],
    mode="dynamic",  # Force Playwright
    schema={
        "post_text": {"selector": ".post-content::text", "type": "text"},
        "author": {"selector": ".author-name::text", "type": "text"},
        "likes": {"selector": ".like-count::text", "type": "int"}
    },
    pagination={
        "type": "infinite_scroll",
        "infinite_scroll": {
            "max_scrolls": 20,
            "scroll_delay": 3000
        },
        "item_selector": ".post"
    },
    headless=True,
    timeout=60
)
```

### Example 4: Using Config Files

**config.yaml:**
```yaml
urls:
  - "http://books.toscrape.com/"
mode: static
schema:
  title:
    selector: "h3 a::attr(title)"
    type: text
  price:
    selector: ".price_color::text"
    type: price
output_file: books.csv
max_pages: 10
```

**Run:**
```bash
python universal_scraper.py --config config.yaml
```

---

## ⚙️ Configuration Guide

### CLI Arguments

```bash
python universal_scraper.py \
  --url "https://example.com" \          # Single URL
  --urls "url1" "url2" "url3" \          # Multiple URLs
  --mode static|dynamic|auto \            # Scraping mode
  --output data.csv \                     # Output file
  --schema '{"field": {...}}' \          # Schema JSON string
  --pagination '{"type": "next"}' \      # Pagination config
  --config config.yaml \                  # Config file
  --proxies "proxy1" "proxy2" \          # Proxy list
  --rate-limit 2.0 \                     # Requests/second
  --concurrency 5 \                      # Parallel requests
  --max-pages 50 \                       # Page limit
  --headless \                           # Browser headless mode
  --no-headless                          # Show browser GUI
```

### Config File Structure

See `config_example.yaml` and `config_example.json` for complete examples.

**Key Sections:**
- `urls`: Target URLs
- `mode`: static/dynamic/auto
- `schema`: Data extraction rules
- `pagination`: Pagination strategy
- `output_format`: Export format
- `rate_limit`: Throttling
- `proxies`: Proxy configuration
- `headers`: Custom HTTP headers

---

## 🔧 Advanced Features

### 1. Custom Data Cleaning

The `DataCleaner` class automatically:
- Strips HTML tags
- Normalizes whitespace
- Parses prices (removes currency symbols)
- Parses dates (converts to ISO format)
- Extracts lists from multiple elements

### 2. Deduplication

```python
# Items are automatically deduplicated based on key fields
# You can specify which fields to use for deduplication
scraper.data_pipeline.add_item(item, key_fields=["id", "url"])
```

### 3. Error Handling

- **Automatic Retries**: Exponential backoff on failures
- **Screenshots**: Save browser screenshots on errors
- **HTML Saving**: Save HTML content when errors occur
- **Logging**: Detailed logs to `scraper.log`

### 4. Anti-Bot Detection

The scraper automatically:
- Rotates user agents
- Uses realistic browser fingerprints
- Implements stealth mode (Playwright)
- Handles Cloudflare, PerimeterX, DataDome

### 5. Robots.txt Compliance

```python
config = ScrapingConfig(
    respect_robots=True  # Checks robots.txt before scraping
)
```

### 6. Concurrent Scraping

```python
config = ScrapingConfig(
    concurrency=10  # Scrape 10 URLs in parallel
)
```

---

## ✅ Best Practices

### 1. Respectful Scraping

- ✅ Always check `robots.txt`
- ✅ Use reasonable rate limits (1-2 req/sec)
- ✅ Rotate user agents
- ✅ Add delays between requests
- ✅ Don't overload servers

### 2. Error Handling

- ✅ Always set `retries` (default: 3)
- ✅ Use `screenshot_on_error=True` for debugging
- ✅ Check logs regularly
- ✅ Handle timeouts appropriately

### 3. Selector Best Practices

- ✅ Use specific selectors (avoid generic tags)
- ✅ Prefer CSS selectors (faster than XPath)
- ✅ Use `::attr()` for attributes
- ✅ Test selectors in browser DevTools first

### 4. Performance

- ✅ Use `static` mode when possible (faster)
- ✅ Use `auto` mode to let scraper decide
- ✅ Set appropriate `max_pages` limits
- ✅ Use concurrency for multiple URLs

### 5. Data Quality

- ✅ Always specify `default` values for optional fields
- ✅ Use regex for extracting specific patterns
- ✅ Validate data types (int, float, price)
- ✅ Clean data after extraction

---

## 🐛 Troubleshooting

### Common Issues

#### 1. "Playwright not installed"
```bash
pip install playwright
playwright install chromium
```

#### 2. "No data extracted"
- Check selectors in browser DevTools
- Verify schema selectors match page structure
- Try `headless=False` to see what browser sees

#### 3. "Timeout errors"
- Increase `timeout` value
- Check if site is slow/blocking
- Try using proxies

#### 4. "403/429 errors"
- Reduce `rate_limit`
- Use proxies
- Rotate user agents
- Switch to `dynamic` mode

#### 5. "JavaScript not detected"
- Force `mode="dynamic"`
- Check if content loads after page load
- Increase wait times

### Debug Mode

```python
config = ScrapingConfig(
    headless=False,  # See browser
    screenshot_on_error=True,  # Save screenshots
    save_html_on_error=True  # Save HTML
)
```

---

## 📚 Learning Path

### Week 1: Basics

1. **Day 1-2**: Understand HTML structure
   - Learn CSS selectors
   - Practice with browser DevTools
   - Read: [MDN CSS Selectors](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors)

2. **Day 3-4**: Run example scrapers
   - Execute `example_books_scraper.py`
   - Execute `example_quotes_scraper.py`
   - Modify schemas and see results

3. **Day 5-7**: Build your first scraper
   - Choose a simple site
   - Define schema
   - Export to CSV/JSON

### Week 2: Intermediate

1. **Day 8-10**: Pagination
   - Implement next button pagination
   - Try page parameter pagination
   - Handle infinite scroll

2. **Day 11-12**: Data Cleaning
   - Parse prices
   - Normalize dates
   - Extract lists

3. **Day 13-14**: Error Handling
   - Add retries
   - Handle timeouts
   - Debug with screenshots

### Week 3: Advanced

1. **Day 15-17**: Dynamic Scraping
   - Learn Playwright basics
   - Scrape JavaScript sites
   - Handle SPAs

2. **Day 18-19**: Proxies & Rate Limiting
   - Configure proxies
   - Implement rate limiting
   - Respect robots.txt

3. **Day 20-21**: Production Deployment
   - Add logging
   - Schedule scrapers
   - Monitor errors

### Week 4: Mastery

1. **Day 22-24**: Complex Sites
   - Handle authentication
   - Bypass anti-bot
   - Scrape large datasets

2. **Day 25-26**: Database Integration
   - Export to SQLite
   - Set up PostgreSQL
   - Use MongoDB

3. **Day 27-28**: Optimization
   - Improve performance
   - Reduce memory usage
   - Parallel processing

---

## 📝 Key Concepts to Memorize

### 1. Schema Structure
```python
{
    "field_name": {
        "selector": "CSS/XPath",
        "type": "text|int|float|price|date|list",
        "regex": "optional pattern",
        "default": "fallback value"
    }
}
```

### 2. Selector Syntax
- `"h1::text"` - Extract text
- `"img::attr(src)"` - Extract attribute
- `"//div[@class='x']"` - XPath
- `".item"` - CSS class

### 3. Pagination Types
- `next` - Next button
- `page_param` - URL parameters
- `numbered` - Numbered URLs
- `infinite_scroll` - Scroll to load

### 4. Modes
- `static` - Fast, no JS
- `dynamic` - Playwright, JS support
- `auto` - Smart detection

### 5. Export Formats
- `csv`, `json`, `jsonl`, `excel`, `sqlite`, `postgresql`, `mongodb`

---

## 🎓 Practice Exercises

### Exercise 1: Simple Blog
Scrape a blog and extract:
- Title
- Author
- Date
- Content
- Tags

### Exercise 2: Product Catalog
Scrape an e-commerce site:
- Product name
- Price
- Rating
- Reviews count
- Image URL

### Exercise 3: News Aggregator
Scrape news articles:
- Headline
- Summary
- Publication date
- Category
- Link

### Exercise 4: Social Media
Scrape social posts (use dynamic mode):
- Post text
- Author
- Likes/Reactions
- Comments count
- Timestamp

---

## 🔗 Additional Resources

- **BeautifulSoup Docs**: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **Playwright Docs**: https://playwright.dev/python/
- **CSS Selectors**: https://www.w3schools.com/cssref/css_selectors.asp
- **XPath Tutorial**: https://www.w3schools.com/xml/xpath_intro.asp
- **Web Scraping Ethics**: Always respect terms of service and robots.txt

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review example scrapers
3. Check logs in `scraper.log`
4. Enable debug mode (`headless=False`)

---

**Happy Scraping! 🚀**

Remember: Always scrape responsibly and ethically. Respect website terms of service and rate limits.


