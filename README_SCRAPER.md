# Universal Web Scraper - Quick Reference

## 🚀 Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers (for dynamic mode)
playwright install chromium
```

## 📁 File Structure

```
blog/
├── universal_scraper.py          # Main scraper (production-ready)
├── example_books_scraper.py      # Books scraping example
├── example_quotes_scraper.py     # Quotes scraping example
├── example_news_scraper.py       # News scraping example
├── example_ecommerce_scraper.py  # E-commerce example
├── requirements.txt              # Python dependencies
├── config_example.yaml           # YAML config template
├── config_example.json           # JSON config template
├── WEB_SCRAPING_GUIDE.md         # Complete learning guide
└── README_SCRAPER.md             # This file
```

## ⚡ Quick Start

### Method 1: CLI

```bash
python universal_scraper.py \
  --url "http://books.toscrape.com/" \
  --mode static \
  --schema '{"title": {"selector": "h3 a::attr(title)", "type": "text"}, "price": {"selector": ".price_color::text", "type": "price"}}' \
  --output books.csv \
  --max-pages 5
```

### Method 2: Python Script

```python
from universal_scraper import UniversalScraper, ScrapingConfig
import asyncio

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
asyncio.run(scraper.scrape())
```

### Method 3: Config File

```bash
python universal_scraper.py --config config_example.yaml
```

## 📚 Examples

Run the example scrapers:

```bash
# Books scraper
python example_books_scraper.py

# Quotes scraper
python example_quotes_scraper.py

# News scraper (requires dynamic mode)
python example_news_scraper.py

# E-commerce scraper
python example_ecommerce_scraper.py
```

## 🎯 Key Concepts

### Schema Definition
```python
schema = {
    "field_name": {
        "selector": "CSS or XPath selector",
        "type": "text|int|float|price|date|list",
        "regex": "optional regex",
        "default": "default value"
    }
}
```

### Modes
- **static**: Fast, for HTML-only sites
- **dynamic**: Playwright, for JavaScript sites
- **auto**: Automatically detects and switches

### Pagination
- `next`: Next button pagination
- `page_param`: URL parameters (?page=1)
- `numbered`: Numbered URLs (/page/1/)
- `infinite_scroll`: Scroll to load more

## 📖 Full Documentation

See [WEB_SCRAPING_GUIDE.md](WEB_SCRAPING_GUIDE.md) for:
- Complete architecture explanation
- Detailed usage examples
- Advanced features
- Best practices
- Troubleshooting
- Learning path

## 🔧 Common Commands

```bash
# Static scraping
python universal_scraper.py --url "URL" --mode static --schema '{}' --output data.csv

# Dynamic scraping
python universal_scraper.py --url "URL" --mode dynamic --schema '{}' --output data.json

# With config file
python universal_scraper.py --config config.yaml

# With proxies
python universal_scraper.py --url "URL" --proxies "http://proxy:8080" --schema '{}'
```

## 📝 Output Formats

- `csv` - CSV file
- `json` - JSON file
- `jsonl` - JSON Lines (one JSON per line)
- `excel` - Excel .xlsx file
- `sqlite` - SQLite database
- `postgresql` - PostgreSQL (requires connection)
- `mongodb` - MongoDB (requires connection)

## ⚠️ Important Notes

1. **Always respect robots.txt** - Set `respect_robots: true`
2. **Use reasonable rate limits** - 1-2 requests/second
3. **Handle errors gracefully** - Enable retries and screenshots
4. **Test selectors first** - Use browser DevTools
5. **Start simple** - Begin with static sites before dynamic

## 🐛 Troubleshooting

- **Playwright errors**: Run `playwright install chromium`
- **No data extracted**: Check selectors in DevTools
- **Timeout errors**: Increase `timeout` value
- **403/429 errors**: Reduce rate limit, use proxies

## 📚 Learning Resources

1. Start with `example_books_scraper.py` (simplest)
2. Read `WEB_SCRAPING_GUIDE.md` (complete guide)
3. Practice with different sites
4. Experiment with pagination
5. Try dynamic mode on JS sites

---

**Happy Scraping! 🚀**


