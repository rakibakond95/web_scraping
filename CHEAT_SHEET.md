# Web Scraping Cheat Sheet

## 🎯 Quick Reference

### Basic Schema Template
```python
schema = {
    "field_name": {
        "selector": "CSS or XPath",
        "type": "text|int|float|price|date|list",
        "regex": "optional pattern",
        "default": "fallback value"
    }
}
```

### Selector Examples

| What to Extract | Selector Example |
|----------------|------------------|
| Text content | `"h1::text"` |
| Attribute | `"img::attr(src)"` |
| CSS class | `".class-name::text"` |
| ID | `"#id-name::text"` |
| XPath | `"//div[@class='x']"` |
| Multiple items | `"type": "list"` |

### Data Types

| Type | Description | Example |
|------|-------------|---------|
| `text` | Plain text | `"Hello World"` |
| `int` | Integer | `42` |
| `float` | Decimal | `3.14` |
| `price` | Currency | `"$19.99"` → `19.99` |
| `date` | ISO date | `"2024-01-15T10:30:00"` |
| `list` | Array | `["item1", "item2"]` |

### Pagination Types

```python
# Next button
{"type": "next", "next_page_selector": "a.next"}

# URL parameter
{"type": "page_param", "page_param": "page"}

# Numbered pages
{"type": "numbered", "base_url": "https://site.com/articles"}

# Infinite scroll
{"type": "infinite_scroll", "infinite_scroll": {"max_scrolls": 10}}
```

### Modes

- `static` - Fast, HTML only
- `dynamic` - Playwright, JavaScript
- `auto` - Auto-detect

### Common Configurations

```python
# Basic
ScrapingConfig(
    urls=["https://example.com"],
    mode="static",
    schema={...},
    output_file="data.csv"
)

# With pagination
ScrapingConfig(
    urls=["https://example.com"],
    mode="static",
    schema={...},
    pagination={"type": "next", "next_page_selector": "a.next"},
    max_pages=10
)

# Dynamic with infinite scroll
ScrapingConfig(
    urls=["https://example.com"],
    mode="dynamic",
    schema={...},
    pagination={"type": "infinite_scroll", ...},
    headless=True
)
```

### CLI Quick Commands

```bash
# Basic
python universal_scraper.py --url "URL" --schema '{}' --output data.csv

# With mode
python universal_scraper.py --url "URL" --mode dynamic --schema '{}'

# With config
python universal_scraper.py --config config.yaml

# With rate limiting
python universal_scraper.py --url "URL" --rate-limit 2.0 --schema '{}'
```

### CSS Selector Cheat Sheet

| Pattern | Selector |
|---------|----------|
| Element | `div` |
| Class | `.class-name` |
| ID | `#id-name` |
| Attribute | `[attr="value"]` |
| Child | `parent > child` |
| Descendant | `parent child` |
| Text | `::text` |
| Attribute | `::attr(name)` |
| First | `:first-child` |
| Last | `:last-child` |
| Nth | `:nth-child(2)` |

### XPath Cheat Sheet

| Pattern | XPath |
|---------|-------|
| Element | `//div` |
| With class | `//div[@class='x']` |
| With text | `//div[text()='Hello']` |
| Contains | `//div[contains(@class, 'x')]` |
| Parent | `//div/..` |
| Following | `//div/following-sibling::*` |

### Common Patterns

#### Extract Price
```python
"price": {
    "selector": ".price::text",
    "type": "price"  # Auto-parses "$19.99" → 19.99
}
```

#### Extract Rating
```python
"rating": {
    "selector": ".rating::attr(class)",
    "type": "text",
    "regex": r"rating-(\d+)"  # Extract number from class
}
```

#### Extract List
```python
"tags": {
    "selector": ".tag::text",
    "type": "list"  # Gets all matching elements
}
```

#### Extract with Default
```python
"description": {
    "selector": ".desc::text",
    "type": "text",
    "default": "No description"  # If not found
}
```

### Error Handling

```python
config = ScrapingConfig(
    retries=3,  # Retry failed requests
    screenshot_on_error=True,  # Save screenshot
    save_html_on_error=True,  # Save HTML
    timeout=30  # Request timeout
)
```

### Rate Limiting

```python
config = ScrapingConfig(
    rate_limit=2.0,  # 2 requests/second
    respect_robots=True  # Check robots.txt
)
```

### Proxy Setup

```python
config = ScrapingConfig(
    proxies=[
        "http://proxy1.com:8080",
        "http://user:pass@proxy2.com:8080"
    ]
)
```

### Export Formats

| Format | Extension | Use Case |
|--------|-----------|----------|
| CSV | `.csv` | Spreadsheets |
| JSON | `.json` | APIs, configs |
| JSONL | `.jsonl` | Streaming data |
| Excel | `.xlsx` | Reports |
| SQLite | `.db` | Local database |

### Debugging Tips

1. **Test selectors in browser DevTools**
2. **Use `headless=False` to see browser**
3. **Enable `screenshot_on_error=True`**
4. **Check `scraper.log` for errors**
5. **Start with simple selectors**

### Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| No data extracted | Check selectors in DevTools |
| Timeout errors | Increase `timeout` value |
| 403/429 errors | Reduce rate limit, use proxies |
| JS not detected | Force `mode="dynamic"` |
| Playwright error | Run `playwright install chromium` |

### Best Practices Checklist

- [ ] Test selectors in browser first
- [ ] Use specific selectors (avoid generic tags)
- [ ] Set reasonable rate limits
- [ ] Respect robots.txt
- [ ] Handle errors gracefully
- [ ] Use appropriate data types
- [ ] Set default values for optional fields
- [ ] Test with small datasets first
- [ ] Enable logging and error screenshots
- [ ] Validate extracted data

---

**Quick Start:**
1. Define schema
2. Set mode (static/dynamic/auto)
3. Configure pagination (if needed)
4. Run scraper
5. Check output file

**Remember:** Always scrape responsibly! 🚀


