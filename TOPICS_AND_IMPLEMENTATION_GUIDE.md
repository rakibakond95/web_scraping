# 📚 Web Scraping - Complete Topics & Implementation Guide

This document breaks down ALL topics from the Web Scraping Guide into clear, actionable learning items. Use this as your checklist to master web scraping step by step.

---

## 🎯 PART 1: FOUNDATION & SETUP

### Topic 1.1: Understanding Web Scraping Basics
**What to Learn:**
- What is web scraping?
- When to use static vs dynamic scraping
- Legal and ethical considerations
- robots.txt and terms of service

**How to Implement:**
- Read about web scraping fundamentals
- Understand the difference between HTML and JavaScript-rendered content
- Always check robots.txt before scraping

**Practice:**
- Visit a website and inspect its robots.txt file
- Identify if a site uses static HTML or JavaScript

---

### Topic 1.2: Installation & Environment Setup
**What to Learn:**
- Installing Python dependencies
- Setting up Playwright browsers
- Understanding the project structure

**How to Implement:**
```bash
# Step 1: Install dependencies
pip install -r requirements.txt

# Step 2: Install Playwright
playwright install chromium

# Step 3: Verify installation
python -c "import requests, bs4, playwright; print('All installed!')"
```

**Practice:**
- Run the installation commands
- Verify all packages are installed correctly
- Check that Playwright browsers are downloaded

---

### Topic 1.3: Project Structure Understanding
**What to Learn:**
- Main scraper file (`universal_scraper.py`)
- Example scrapers location
- Config files structure
- Output file locations

**How to Implement:**
- Navigate through all files in the project
- Read comments in `universal_scraper.py`
- Understand the file organization

**Practice:**
- List all files in the project
- Identify which file does what
- Create a mental map of the project structure

---

## 🏗️ PART 2: ARCHITECTURE & CORE CONCEPTS

### Topic 2.1: Understanding the Scraper Architecture
**What to Learn:**
- UniversalScraper (main orchestrator)
- StaticEngine (requests + BeautifulSoup)
- DynamicEngine (Playwright)
- DataPipeline (processing and export)
- Supporting classes (RateLimiter, ProxyManager, etc.)

**How to Implement:**
- Read the architecture section in the guide
- Understand the data flow: URL → Engine → Parse → Export
- Know when each component is used

**Practice:**
- Draw a diagram of the architecture
- Trace a request through the system
- Identify which engine handles which scenario

---

### Topic 2.2: Mode Selection (Static/Dynamic/Auto)
**What to Learn:**
- Static mode: Fast, HTML-only sites
- Dynamic mode: JavaScript-rendered content
- Auto mode: Automatic detection and switching

**How to Implement:**
```python
# Static mode - for HTML-only sites
config = ScrapingConfig(mode="static", ...)

# Dynamic mode - for JavaScript sites
config = ScrapingConfig(mode="dynamic", ...)

# Auto mode - let scraper decide
config = ScrapingConfig(mode="auto", ...)
```

**Practice:**
- Test static mode on books.toscrape.com
- Test dynamic mode on a JavaScript site
- Compare auto mode behavior

---

### Topic 2.3: Data Flow Understanding
**What to Learn:**
- URL input → Engine selection
- HTML fetching → Parsing with schema
- Data cleaning → Deduplication → Export

**How to Implement:**
- Trace through the code to understand flow
- Add print statements to see each step
- Monitor logs during scraping

**Practice:**
- Run a scraper with verbose logging
- Observe each step in the process
- Understand where data transforms happen

---

## 📖 PART 3: SCHEMA DEFINITION & SELECTORS

### Topic 3.1: Schema Structure
**What to Learn:**
- What is a schema?
- Field name definition
- Selector specification
- Data type selection
- Optional parameters (regex, default)

**How to Implement:**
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

**Practice:**
- Create a schema for a simple page
- Define 5 different fields
- Test with different data types

---

### Topic 3.2: CSS Selectors
**What to Learn:**
- Basic CSS selector syntax
- Class selectors (`.class-name`)
- ID selectors (`#id-name`)
- Attribute selectors (`[attr="value"]`)
- Descendant selectors (`parent child`)
- Child selectors (`parent > child`)
- Pseudo-selectors (`:first-child`, `:nth-child()`)

**How to Implement:**
```python
# Text extraction
"selector": "h1::text"

# Attribute extraction
"selector": "img::attr(src)"

# Class selector
"selector": ".product-name::text"

# ID selector
"selector": "#main-content::text"

# Descendant
"selector": "div.product h2::text"

# Child
"selector": "ul > li::text"
```

**Practice:**
- Practice with browser DevTools
- Write selectors for 10 different elements
- Test selectors on real websites
- Use Chrome DevTools to verify selectors

---

### Topic 3.3: XPath Selectors
**What to Learn:**
- XPath syntax basics
- Element selection (`//div`)
- Attribute selection (`[@class='x']`)
- Text matching (`[text()='Hello']`)
- Contains function (`contains(@class, 'x')`)
- Parent/child navigation

**How to Implement:**
```python
# Basic element
"selector": "//div"

# With class
"selector": "//div[@class='content']"

# With text
"selector": "//div[text()='Hello']"

# Contains
"selector": "//div[contains(@class, 'product')]"

# Parent
"selector": "//div/.."

# Following sibling
"selector": "//div/following-sibling::*"
```

**Practice:**
- Learn XPath syntax
- Convert CSS selectors to XPath
- Use XPath when CSS is insufficient
- Test in browser console: `$x("//div[@class='x']")`

---

### Topic 3.4: Data Types
**What to Learn:**
- `text`: Plain text extraction
- `int`: Integer extraction
- `float`: Decimal number extraction
- `price`: Currency parsing
- `date`: Date parsing and normalization
- `list`: Multiple elements extraction

**How to Implement:**
```python
# Text
{"selector": ".title::text", "type": "text"}

# Integer
{"selector": ".count::text", "type": "int"}

# Float
{"selector": ".rating::text", "type": "float"}

# Price (auto-parses "$19.99" → 19.99)
{"selector": ".price::text", "type": "price"}

# Date (converts to ISO format)
{"selector": ".date::attr(datetime)", "type": "date"}

# List (gets all matching elements)
{"selector": ".tag::text", "type": "list"}
```

**Practice:**
- Create schemas using each data type
- Test price parsing with different formats
- Test date parsing with various date formats
- Extract lists from multiple elements

---

### Topic 3.5: Regex Patterns
**What to Learn:**
- When to use regex
- Basic regex syntax
- Capturing groups
- Extracting specific patterns

**How to Implement:**
```python
# Extract rating from class name
{
    "selector": ".rating::attr(class)",
    "type": "text",
    "regex": r"rating-(\d+)"  # Extracts number
}

# Extract percentage
{
    "selector": ".discount::text",
    "type": "text",
    "regex": r"(\d+)%"  # Extracts percentage
}
```

**Practice:**
- Write regex patterns for common scenarios
- Extract numbers from text
- Extract specific patterns from attributes
- Test regex patterns online (regex101.com)

---

### Topic 3.6: Default Values
**What to Learn:**
- When to use default values
- Handling missing data
- Providing fallback values

**How to Implement:**
```python
{
    "selector": ".description::text",
    "type": "text",
    "default": "No description available"
}
```

**Practice:**
- Add default values to optional fields
- Handle cases where selectors don't match
- Ensure data consistency with defaults

---

## 🔄 PART 4: PAGINATION

### Topic 4.1: Understanding Pagination
**What to Learn:**
- What is pagination?
- Different pagination types
- When to use each type
- Item selector concept

**How to Implement:**
- Identify pagination on websites
- Determine which type is used
- Find the item container selector

**Practice:**
- Visit different websites and identify pagination
- Classify pagination types
- Find item selectors for each page

---

### Topic 4.2: Next Button Pagination
**What to Learn:**
- Sites with "Next" buttons
- Finding the next button selector
- Item container identification

**How to Implement:**
```python
pagination = {
    "type": "next",
    "next_page_selector": "a.next-page",  # CSS selector for next button
    "item_selector": ".product-item"  # Container for each item
}
```

**Practice:**
- Implement next button pagination
- Scrape multiple pages
- Handle last page detection

---

### Topic 4.3: Page Parameter Pagination
**What to Learn:**
- URL parameter pagination (?page=1, ?page=2)
- Identifying the parameter name
- Constructing URLs programmatically

**How to Implement:**
```python
pagination = {
    "type": "page_param",
    "page_param": "page",  # Parameter name
    "item_selector": ".quote"
}
# Handles: ?page=1, ?page=2, etc.
```

**Practice:**
- Implement page parameter pagination
- Handle different parameter names
- Test with various page numbers

---

### Topic 4.4: Numbered Pages Pagination
**What to Learn:**
- Numbered URL patterns (/page/1/, /page/2/)
- Base URL identification
- URL construction

**How to Implement:**
```python
pagination = {
    "type": "numbered",
    "base_url": "https://site.com/articles",
    "item_selector": ".article"
}
# Handles: /articles/page/1/, /articles/page/2/, etc.
```

**Practice:**
- Implement numbered page pagination
- Handle different URL patterns
- Test with various page numbers

---

### Topic 4.5: Infinite Scroll Pagination
**What to Learn:**
- What is infinite scroll?
- Scroll detection
- Waiting for new content
- Max scrolls configuration

**How to Implement:**
```python
pagination = {
    "type": "infinite_scroll",
    "infinite_scroll": {
        "max_scrolls": 10,  # Maximum number of scrolls
        "scroll_delay": 2000,  # Wait time in milliseconds
        "wait_for_selector": ".new-item"  # Wait for new content
    },
    "item_selector": ".item"
}
```

**Practice:**
- Implement infinite scroll pagination
- Test with different scroll delays
- Handle content loading times
- Set appropriate max scrolls

---

### Topic 4.6: Pagination Best Practices
**What to Learn:**
- Setting max_pages limits
- Handling edge cases (last page, no next button)
- Error handling in pagination
- Performance considerations

**How to Implement:**
```python
config = ScrapingConfig(
    pagination={...},
    max_pages=50  # Limit pages to scrape
)
```

**Practice:**
- Set appropriate page limits
- Handle pagination errors
- Test with different page counts
- Monitor pagination performance

---

## 🚦 PART 5: RATE LIMITING & RESPECTFUL SCRAPING

### Topic 5.1: Understanding Rate Limiting
**What to Learn:**
- Why rate limiting is important
- Requests per second concept
- Randomization for natural behavior
- Domain-specific rate limiting

**How to Implement:**
```python
config = ScrapingConfig(
    rate_limit=2.0,  # 2 requests per second
    # Randomization adds 20% variance (0.8x to 1.2x delay)
)
```

**Practice:**
- Set different rate limits
- Test with various RPS values
- Observe delay behavior
- Monitor server response

---

### Topic 5.2: Robots.txt Compliance
**What to Learn:**
- What is robots.txt?
- How to read robots.txt
- Respecting crawl delays
- Handling disallowed paths

**How to Implement:**
```python
config = ScrapingConfig(
    respect_robots=True  # Checks robots.txt before scraping
)
```

**Practice:**
- Check robots.txt for different sites
- Understand crawl-delay directives
- Respect disallowed paths
- Test robots.txt checking

---

### Topic 5.3: User Agent Rotation
**What to Learn:**
- What is a user agent?
- Why rotate user agents?
- Realistic user agent strings
- Browser fingerprinting

**How to Implement:**
```python
config = ScrapingConfig(
    user_agent_rotation=True  # Automatically rotates user agents
)
```

**Practice:**
- Enable user agent rotation
- Test with different user agents
- Verify rotation is working
- Check server logs for user agents

---

### Topic 5.4: Delays and Randomization
**What to Learn:**
- Fixed vs random delays
- Natural scraping patterns
- Avoiding detection
- Timing strategies

**How to Implement:**
- Rate limiter automatically randomizes delays
- Configure appropriate delays
- Test delay patterns
- Monitor scraping behavior

**Practice:**
- Implement custom delays
- Test randomization
- Observe natural patterns
- Adjust delay strategies

---

## 🔐 PART 6: PROXIES & ANTI-BOT

### Topic 6.1: Understanding Proxies
**What to Learn:**
- What are proxies?
- When to use proxies
- Types of proxies (HTTP, HTTPS, SOCKS5)
- Proxy authentication

**How to Implement:**
```python
config = ScrapingConfig(
    proxies=[
        "http://proxy1.com:8080",
        "http://user:pass@proxy2.com:8080",
        "socks5://proxy3.com:1080"
    ]
)
```

**Practice:**
- Configure proxies
- Test proxy rotation
- Handle proxy authentication
- Test proxy reliability

---

### Topic 6.2: Proxy Rotation
**What to Learn:**
- Why rotate proxies?
- Proxy rotation strategies
- Handling failed proxies
- Proxy health checking

**How to Implement:**
- ProxyManager automatically rotates proxies
- Configure proxy list
- Test rotation behavior
- Handle proxy failures

**Practice:**
- Set up multiple proxies
- Test rotation logic
- Handle proxy errors
- Monitor proxy performance

---

### Topic 6.3: Anti-Bot Detection
**What to Learn:**
- Common anti-bot systems (Cloudflare, PerimeterX, DataDome)
- Detection methods
- Bypass strategies
- Stealth mode implementation

**How to Implement:**
```python
# Dynamic mode automatically uses stealth
config = ScrapingConfig(
    mode="dynamic",  # Uses Playwright with stealth
    headless=True
)
```

**Practice:**
- Test on sites with anti-bot
- Compare static vs dynamic modes
- Use stealth features
- Handle detection challenges

---

### Topic 6.4: Browser Fingerprinting
**What to Learn:**
- What is browser fingerprinting?
- How to mimic real browsers
- Viewport settings
- Plugin simulation

**How to Implement:**
- DynamicEngine automatically sets realistic fingerprints
- Configure viewport sizes
- Test fingerprint behavior
- Verify browser characteristics

**Practice:**
- Test browser fingerprints
- Compare different configurations
- Verify realistic behavior
- Handle fingerprint detection

---

## 📤 PART 7: EXPORT FORMATS

### Topic 7.1: CSV Export
**What to Learn:**
- When to use CSV
- CSV structure
- Encoding considerations
- Spreadsheet compatibility

**How to Implement:**
```python
config = ScrapingConfig(
    output_format="csv",
    output_file="data.csv"
)
```

**Practice:**
- Export data to CSV
- Open in Excel/Google Sheets
- Handle special characters
- Test with large datasets

---

### Topic 7.2: JSON Export
**What to Learn:**
- JSON structure
- When to use JSON
- Pretty printing
- Nested data handling

**How to Implement:**
```python
config = ScrapingConfig(
    output_format="json",
    output_file="data.json"
)
```

**Practice:**
- Export to JSON
- Parse JSON files
- Handle nested structures
- Validate JSON format

---

### Topic 7.3: JSONL Export
**What to Learn:**
- What is JSONL?
- Streaming data format
- One JSON per line
- When to use JSONL

**How to Implement:**
```python
config = ScrapingConfig(
    output_format="jsonl",
    output_file="data.jsonl"
)
```

**Practice:**
- Export to JSONL
- Process line by line
- Handle streaming data
- Compare with JSON

---

### Topic 7.4: Excel Export
**What to Learn:**
- Excel file format (.xlsx)
- Multiple sheets support
- Formatting options
- Large file handling

**How to Implement:**
```python
config = ScrapingConfig(
    output_format="excel",
    output_file="data.xlsx"
)
```

**Practice:**
- Export to Excel
- Open in spreadsheet software
- Format data
- Handle large files

---

### Topic 7.5: SQLite Export
**What to Learn:**
- What is SQLite?
- Database structure
- Table creation
- Querying data

**How to Implement:**
```python
config = ScrapingConfig(
    output_format="sqlite",
    output_file="data.db"
)
```

**Practice:**
- Export to SQLite
- Query data with SQL
- Use database tools
- Handle relationships

---

### Topic 7.6: PostgreSQL Export
**What to Learn:**
- PostgreSQL basics
- Connection strings
- Table creation
- Data insertion

**How to Implement:**
- Requires connection string configuration
- Set up PostgreSQL database
- Configure connection
- Export data

**Practice:**
- Set up PostgreSQL
- Configure connection
- Export data
- Query database

---

### Topic 7.7: MongoDB Export
**What to Learn:**
- MongoDB basics
- Document structure
- Collection creation
- Data insertion

**How to Implement:**
- Requires connection string
- Set up MongoDB
- Configure connection
- Export documents

**Practice:**
- Set up MongoDB
- Configure connection
- Export documents
- Query collections

---

## 🧹 PART 8: DATA CLEANING & PROCESSING

### Topic 8.1: HTML Stripping
**What to Learn:**
- Removing HTML tags
- Extracting text only
- Handling nested tags
- Preserving structure

**How to Implement:**
- DataCleaner automatically strips HTML
- Use `type: "text"` in schema
- Test HTML removal
- Verify clean output

**Practice:**
- Test HTML stripping
- Handle various HTML structures
- Preserve important formatting
- Clean messy HTML

---

### Topic 8.2: Whitespace Normalization
**What to Learn:**
- Normalizing spaces
- Removing extra whitespace
- Handling line breaks
- Trimming strings

**How to Implement:**
- DataCleaner automatically normalizes whitespace
- Test with various whitespace patterns
- Verify normalization
- Handle edge cases

**Practice:**
- Test whitespace normalization
- Handle different whitespace types
- Verify clean output
- Test with real data

---

### Topic 8.3: Price Parsing
**What to Learn:**
- Currency symbol removal
- Comma handling
- Decimal point handling
- Multiple currency formats

**How to Implement:**
```python
{
    "selector": ".price::text",
    "type": "price"  # Automatically parses "$19.99" → 19.99
}
```

**Practice:**
- Test price parsing
- Handle different currencies
- Test various formats
- Verify numeric output

---

### Topic 8.4: Date Parsing
**What to Learn:**
- Date format recognition
- ISO format conversion
- Timezone handling
- Various date formats

**How to Implement:**
```python
{
    "selector": ".date::attr(datetime)",
    "type": "date"  # Converts to ISO format
}
```

**Practice:**
- Test date parsing
- Handle different formats
- Convert to ISO format
- Verify date accuracy

---

### Topic 8.5: List Extraction
**What to Learn:**
- Multiple element extraction
- Array creation
- Handling empty lists
- List normalization

**How to Implement:**
```python
{
    "selector": ".tag::text",
    "type": "list"  # Gets all matching elements
}
```

**Practice:**
- Extract lists
- Handle multiple elements
- Test with various structures
- Normalize list data

---

### Topic 8.6: Deduplication
**What to Learn:**
- What is deduplication?
- Key field selection
- Hash-based deduplication
- Handling duplicates

**How to Implement:**
```python
# Items are automatically deduplicated based on key fields
scraper.data_pipeline.add_item(item, key_fields=["id", "url"])
```

**Practice:**
- Implement deduplication
- Choose key fields
- Test duplicate detection
- Handle edge cases

---

## ⚠️ PART 9: ERROR HANDLING

### Topic 9.1: Retry Logic
**What to Learn:**
- Why retries are important
- Exponential backoff
- Retry strategies
- Max retry limits

**How to Implement:**
```python
config = ScrapingConfig(
    retries=3  # Retry failed requests 3 times
)
```

**Practice:**
- Configure retries
- Test retry behavior
- Handle different error types
- Monitor retry patterns

---

### Topic 9.2: Timeout Handling
**What to Learn:**
- What are timeouts?
- Setting appropriate timeouts
- Handling slow responses
- Timeout errors

**How to Implement:**
```python
config = ScrapingConfig(
    timeout=30  # 30 second timeout
)
```

**Practice:**
- Set timeouts
- Test timeout behavior
- Handle timeout errors
- Adjust for slow sites

---

### Topic 9.3: Error Screenshots
**What to Learn:**
- When to take screenshots
- Debugging with screenshots
- Screenshot naming
- Error analysis

**How to Implement:**
```python
config = ScrapingConfig(
    screenshot_on_error=True  # Save screenshot on error
)
```

**Practice:**
- Enable error screenshots
- Analyze error screenshots
- Debug issues
- Improve error handling

---

### Topic 9.4: HTML Saving on Errors
**What to Learn:**
- Saving HTML for debugging
- Analyzing failed pages
- HTML file management
- Error investigation

**How to Implement:**
```python
config = ScrapingConfig(
    save_html_on_error=True  # Save HTML when errors occur
)
```

**Practice:**
- Enable HTML saving
- Analyze saved HTML
- Debug parsing issues
- Improve selectors

---

### Topic 9.5: Logging
**What to Learn:**
- Log levels (INFO, WARNING, ERROR)
- Log file management
- Structured logging
- Log analysis

**How to Implement:**
- Logs automatically saved to `scraper.log`
- Check logs regularly
- Analyze log patterns
- Use logs for debugging

**Practice:**
- Review log files
- Understand log messages
- Use logs for debugging
- Set up log monitoring

---

## 🚀 PART 10: ADVANCED FEATURES

### Topic 10.1: Concurrent Scraping
**What to Learn:**
- Parallel processing
- Concurrency limits
- Performance optimization
- Resource management

**How to Implement:**
```python
config = ScrapingConfig(
    concurrency=10  # Scrape 10 URLs in parallel
)
```

**Practice:**
- Configure concurrency
- Test parallel scraping
- Monitor performance
- Handle resource limits

---

### Topic 10.2: Sitemap Parsing
**What to Learn:**
- What is a sitemap?
- XML sitemap structure
- Extracting URLs from sitemaps
- Sitemap.xml handling

**How to Implement:**
```python
config = ScrapingConfig(
    urls=["https://site.com/sitemap.xml"]  # Automatically parsed
)
```

**Practice:**
- Parse sitemaps
- Extract URLs
- Handle large sitemaps
- Test sitemap parsing

---

### Topic 10.3: Multiple URL Scraping
**What to Learn:**
- Scraping multiple URLs
- URL list management
- Batch processing
- Progress tracking

**How to Implement:**
```python
config = ScrapingConfig(
    urls=[
        "https://site.com/page1",
        "https://site.com/page2",
        "https://site.com/page3"
    ]
)
```

**Practice:**
- Scrape multiple URLs
- Manage URL lists
- Track progress
- Handle failures

---

### Topic 10.4: Custom Headers
**What to Learn:**
- HTTP headers
- Custom header configuration
- Authentication headers
- Header rotation

**How to Implement:**
```python
config = ScrapingConfig(
    headers={
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9"
    }
)
```

**Practice:**
- Configure custom headers
- Test header behavior
- Handle authentication
- Rotate headers

---

### Topic 10.5: Login & Authentication
**What to Learn:**
- Form-based login
- Cookie handling
- Session management
- Authentication tokens

**How to Implement:**
```python
config = ScrapingConfig(
    login={
        "url": "https://site.com/login",
        "username_selector": "#username",
        "password_selector": "#password",
        "submit_selector": "button[type='submit']"
    }
)
```

**Practice:**
- Implement login
- Handle sessions
- Manage cookies
- Test authentication

---

## 📝 PART 11: CONFIGURATION

### Topic 11.1: CLI Arguments
**What to Learn:**
- Command-line interface
- Argument parsing
- Required vs optional arguments
- Argument combinations

**How to Implement:**
```bash
python universal_scraper.py \
  --url "https://example.com" \
  --mode static \
  --schema '{"field": {...}}' \
  --output data.csv
```

**Practice:**
- Use CLI arguments
- Combine arguments
- Test different combinations
- Handle argument errors

---

### Topic 11.2: YAML Configuration
**What to Learn:**
- YAML syntax
- Config file structure
- Nested configurations
- YAML best practices

**How to Implement:**
```yaml
urls:
  - "http://books.toscrape.com/"
mode: static
schema:
  title:
    selector: "h3 a::attr(title)"
    type: text
output_file: books.csv
```

**Practice:**
- Create YAML configs
- Test config loading
- Handle config errors
- Organize complex configs

---

### Topic 11.3: JSON Configuration
**What to Learn:**
- JSON syntax
- Config file structure
- JSON validation
- Config management

**How to Implement:**
```json
{
  "urls": ["http://quotes.toscrape.com/"],
  "mode": "static",
  "schema": {
    "quote": {
      "selector": ".text::text",
      "type": "text"
    }
  }
}
```

**Practice:**
- Create JSON configs
- Validate JSON
- Test config loading
- Handle config errors

---

### Topic 11.4: Config File Best Practices
**What to Learn:**
- Organizing configs
- Reusable configs
- Environment-specific configs
- Config versioning

**How to Implement:**
- Create template configs
- Organize by project
- Use environment variables
- Version control configs

**Practice:**
- Organize config files
- Create templates
- Test config management
- Document configs

---

## 🎓 PART 12: PRACTICAL IMPLEMENTATION

### Topic 12.1: Simple Blog Scraper
**What to Extract:**
- Title
- Author
- Date
- Content
- Tags

**Implementation Steps:**
1. Identify selectors for each field
2. Create schema
3. Test on single page
4. Add pagination if needed
5. Export to CSV/JSON

**Practice:**
- Build complete blog scraper
- Handle different blog structures
- Test with multiple blogs
- Export and verify data

---

### Topic 12.2: E-commerce Product Scraper
**What to Extract:**
- Product name
- Price
- Rating
- Reviews count
- Image URL
- Description

**Implementation Steps:**
1. Analyze product page structure
2. Create comprehensive schema
3. Handle pagination
4. Parse prices and ratings
5. Export to Excel/SQLite

**Practice:**
- Build product scraper
- Handle different product types
- Test pagination
- Verify data quality

---

### Topic 12.3: News Article Scraper
**What to Extract:**
- Headline
- Summary
- Publication date
- Category
- Link
- Author

**Implementation Steps:**
1. Identify article structure
2. Create schema with date parsing
3. Handle article lists
4. Implement pagination
5. Export to JSON/SQLite

**Practice:**
- Build news scraper
- Handle different news sites
- Parse dates correctly
- Export structured data

---

### Topic 12.4: Social Media Scraper (Dynamic)
**What to Extract:**
- Post text
- Author
- Likes/Reactions
- Comments count
- Timestamp
- Media URLs

**Implementation Steps:**
1. Use dynamic mode
2. Handle infinite scroll
3. Wait for content loading
4. Extract social media data
5. Handle authentication if needed

**Practice:**
- Build social media scraper
- Handle JavaScript rendering
- Implement infinite scroll
- Test with real platforms

---

## ✅ PART 13: BEST PRACTICES

### Topic 13.1: Respectful Scraping
**What to Learn:**
- Always check robots.txt
- Use reasonable rate limits
- Rotate user agents
- Add delays between requests
- Don't overload servers

**Implementation:**
- Enable robots.txt checking
- Set appropriate rate limits
- Use user agent rotation
- Add delays
- Monitor server response

**Practice:**
- Implement all respectful practices
- Test on real sites
- Monitor behavior
- Adjust as needed

---

### Topic 13.2: Error Handling Best Practices
**What to Learn:**
- Always set retries
- Use screenshots for debugging
- Check logs regularly
- Handle timeouts appropriately
- Graceful failure handling

**Implementation:**
- Configure retries
- Enable error screenshots
- Set up log monitoring
- Handle all error types
- Test error scenarios

**Practice:**
- Implement comprehensive error handling
- Test error scenarios
- Debug with tools
- Improve error recovery

---

### Topic 13.3: Selector Best Practices
**What to Learn:**
- Use specific selectors
- Prefer CSS over XPath
- Use ::attr() for attributes
- Test in DevTools first
- Avoid brittle selectors

**Implementation:**
- Write specific selectors
- Test in browser
- Use appropriate selector types
- Avoid generic tags
- Document selectors

**Practice:**
- Write good selectors
- Test thoroughly
- Handle selector failures
- Update when sites change

---

### Topic 13.4: Performance Optimization
**What to Learn:**
- Use static mode when possible
- Set appropriate limits
- Use concurrency wisely
- Optimize selectors
- Cache when possible

**Implementation:**
- Choose right mode
- Set page limits
- Configure concurrency
- Optimize code
- Monitor performance

**Practice:**
- Optimize scrapers
- Test performance
- Compare modes
- Improve speed

---

### Topic 13.5: Data Quality
**What to Learn:**
- Always specify defaults
- Use regex for patterns
- Validate data types
- Clean data after extraction
- Verify data accuracy

**Implementation:**
- Add default values
- Use regex appropriately
- Validate types
- Clean data
- Verify results

**Practice:**
- Ensure data quality
- Test validation
- Clean data properly
- Verify accuracy

---

## 🐛 PART 14: TROUBLESHOOTING

### Topic 14.1: Common Issues
**What to Learn:**
- Playwright installation issues
- No data extracted
- Timeout errors
- 403/429 errors
- JavaScript detection issues

**Solutions:**
- Install Playwright: `playwright install chromium`
- Check selectors in DevTools
- Increase timeout values
- Reduce rate limit, use proxies
- Force dynamic mode

**Practice:**
- Encounter and solve issues
- Document solutions
- Build troubleshooting skills
- Help others debug

---

### Topic 14.2: Debug Mode
**What to Learn:**
- Enabling debug mode
- Viewing browser
- Analyzing screenshots
- Reading logs
- Using DevTools

**Implementation:**
```python
config = ScrapingConfig(
    headless=False,  # See browser
    screenshot_on_error=True,
    save_html_on_error=True
)
```

**Practice:**
- Use debug mode
- Analyze errors
- Fix issues
- Improve debugging skills

---

### Topic 14.3: Selector Debugging
**What to Learn:**
- Testing selectors
- Using browser console
- Verifying matches
- Handling changes
- Updating selectors

**Implementation:**
- Test in browser DevTools
- Use console: `document.querySelectorAll('.selector')`
- Verify XPath: `$x("//div[@class='x']")`
- Update when needed

**Practice:**
- Debug selectors
- Test thoroughly
- Handle changes
- Update quickly

---

## 📚 PART 15: LEARNING PATH

### Week 1: Basics
**Day 1-2:** Understand HTML structure, CSS selectors, DevTools
**Day 3-4:** Run example scrapers, modify schemas
**Day 5-7:** Build first scraper, export data

### Week 2: Intermediate
**Day 8-10:** Implement pagination (all types)
**Day 11-12:** Data cleaning (prices, dates, lists)
**Day 13-14:** Error handling (retries, timeouts, debugging)

### Week 3: Advanced
**Day 15-17:** Dynamic scraping (Playwright, JavaScript)
**Day 18-19:** Proxies and rate limiting
**Day 20-21:** Production deployment (logging, scheduling)

### Week 4: Mastery
**Day 22-24:** Complex sites (authentication, anti-bot)
**Day 25-26:** Database integration (SQLite, PostgreSQL, MongoDB)
**Day 27-28:** Optimization (performance, memory, parallel processing)

---

## 🎯 IMPLEMENTATION CHECKLIST

Use this checklist to track your progress:

### Foundation
- [ ] Installation complete
- [ ] Understand architecture
- [ ] Know all components

### Core Concepts
- [ ] Schema definition mastered
- [ ] CSS selectors proficient
- [ ] XPath selectors understood
- [ ] All data types used
- [ ] Regex patterns applied

### Pagination
- [ ] Next button implemented
- [ ] Page params implemented
- [ ] Numbered pages implemented
- [ ] Infinite scroll implemented

### Advanced
- [ ] Rate limiting configured
- [ ] Proxies set up
- [ ] Error handling complete
- [ ] All export formats tested
- [ ] Dynamic mode mastered

### Projects
- [ ] Blog scraper built
- [ ] E-commerce scraper built
- [ ] News scraper built
- [ ] Social media scraper built

### Best Practices
- [ ] Respectful scraping implemented
- [ ] Error handling comprehensive
- [ ] Selectors optimized
- [ ] Performance optimized
- [ ] Data quality ensured

---

## 📖 KEY CONCEPTS TO MEMORIZE

1. **Schema Structure**: Field name → selector → type → optional params
2. **Selector Syntax**: CSS (`::text`, `::attr()`), XPath (`//div[@class='x']`)
3. **Pagination Types**: `next`, `page_param`, `numbered`, `infinite_scroll`
4. **Modes**: `static` (fast), `dynamic` (JS), `auto` (smart)
5. **Export Formats**: `csv`, `json`, `jsonl`, `excel`, `sqlite`, `postgresql`, `mongodb`
6. **Data Types**: `text`, `int`, `float`, `price`, `date`, `list`

---

**Remember:** Practice is key! Build scrapers, experiment, and learn from mistakes. Happy scraping! 🚀


