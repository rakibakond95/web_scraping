# 🎓 Web Scraping Learning Package - Start Here!

Welcome! This package contains everything you need to learn and master web scraping.

## 📦 What's Included

### 1. **Main Scraper** (`universal_scraper.py`)
   - Production-ready, enterprise-grade scraper
   - Handles 99% of real-world scenarios
   - 1000+ lines of well-documented code
   - Dual-mode engine (static + dynamic)
   - Full configurability

### 2. **Example Scrapers** (4 files)
   - `example_books_scraper.py` - Simple static scraping
   - `example_quotes_scraper.py` - Pagination with page params
   - `example_news_scraper.py` - Dynamic/JavaScript sites
   - `example_ecommerce_scraper.py` - Complex product scraping

### 3. **Documentation** (3 guides)
   - `WEB_SCRAPING_GUIDE.md` - Complete learning guide (200+ pages worth)
   - `README_SCRAPER.md` - Quick reference
   - `CHEAT_SHEET.md` - Quick lookup table

### 4. **Configuration Files**
   - `config_example.yaml` - YAML config template
   - `config_example.json` - JSON config template
   - `requirements.txt` - All dependencies

## 🚀 How to Use This Package

### Step 1: Installation (5 minutes)

```bash
# Navigate to the blog directory
cd blog

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Step 2: Run Your First Scraper (2 minutes)

```bash
# Run the books example
python example_books_scraper.py
```

This will scrape books.toscrape.com and save to `books_data.csv`.

### Step 3: Read the Documentation

**Start here:**
1. **`CHEAT_SHEET.md`** - Quick reference (5 min read)
2. **`README_SCRAPER.md`** - Overview and examples (10 min read)
3. **`WEB_SCRAPING_GUIDE.md`** - Complete guide (1-2 hour read)

### Step 4: Practice

1. Modify `example_books_scraper.py` to extract different fields
2. Try `example_quotes_scraper.py` to understand pagination
3. Create your own scraper for a simple site
4. Progress to dynamic scraping with `example_news_scraper.py`

## 📚 Learning Path

### Week 1: Basics
- [ ] Read `CHEAT_SHEET.md`
- [ ] Run all example scrapers
- [ ] Understand schema definition
- [ ] Practice CSS selectors

### Week 2: Intermediate
- [ ] Read `WEB_SCRAPING_GUIDE.md` (Core Concepts section)
- [ ] Implement pagination
- [ ] Learn data cleaning
- [ ] Handle errors

### Week 3: Advanced
- [ ] Read `WEB_SCRAPING_GUIDE.md` (Advanced Features)
- [ ] Use dynamic mode
- [ ] Configure proxies
- [ ] Export to databases

### Week 4: Mastery
- [ ] Scrape complex sites
- [ ] Handle authentication
- [ ] Optimize performance
- [ ] Deploy to production

## 🎯 Quick Start Examples

### Example 1: Simple Scraping (30 seconds)

```python
from universal_scraper import UniversalScraper, ScrapingConfig
import asyncio

config = ScrapingConfig(
    urls=["http://quotes.toscrape.com/"],
    mode="static",
    schema={
        "quote": {"selector": ".text::text", "type": "text"},
        "author": {"selector": ".author::text", "type": "text"}
    },
    output_file="quotes.json"
)

scraper = UniversalScraper(config)
asyncio.run(scraper.scrape())
```

### Example 2: With Pagination (1 minute)

```python
config = ScrapingConfig(
    urls=["http://books.toscrape.com/"],
    mode="static",
    schema={
        "title": {"selector": "h3 a::attr(title)", "type": "text"},
        "price": {"selector": ".price_color::text", "type": "price"}
    },
    pagination={
        "type": "next",
        "next_page_selector": "li.next a",
        "item_selector": "article.product_pod"
    },
    output_file="books.csv",
    max_pages=10
)
```

### Example 3: Using Config File (30 seconds)

```bash
python universal_scraper.py --config config_example.yaml
```

## 📖 Documentation Guide

| File | Purpose | Read Time |
|------|---------|-----------|
| `CHEAT_SHEET.md` | Quick reference | 5 min |
| `README_SCRAPER.md` | Overview & examples | 10 min |
| `WEB_SCRAPING_GUIDE.md` | Complete guide | 1-2 hours |

## 🔧 Key Features to Learn

1. **Schema Definition** - How to define what to extract
2. **Selectors** - CSS and XPath selectors
3. **Pagination** - Handling multiple pages
4. **Data Types** - text, int, float, price, date, list
5. **Modes** - static, dynamic, auto
6. **Export Formats** - CSV, JSON, Excel, SQLite, etc.
7. **Error Handling** - Retries, screenshots, logging
8. **Rate Limiting** - Respectful scraping

## 💡 Tips for Learning

1. **Start Simple**: Begin with `example_books_scraper.py`
2. **Experiment**: Modify examples and see what happens
3. **Use DevTools**: Test selectors in browser first
4. **Read Logs**: Check `scraper.log` for errors
5. **Practice**: Scrape different types of sites

## 🎓 What You'll Learn

After completing this package, you'll be able to:

- ✅ Scrape static HTML sites
- ✅ Handle JavaScript-rendered content
- ✅ Implement pagination strategies
- ✅ Clean and normalize data
- ✅ Export to multiple formats
- ✅ Handle errors gracefully
- ✅ Respect rate limits and robots.txt
- ✅ Use proxies and authentication
- ✅ Deploy production scrapers

## 🐛 Troubleshooting

**Problem**: Import errors
**Solution**: Run `pip install -r requirements.txt`

**Problem**: Playwright errors
**Solution**: Run `playwright install chromium`

**Problem**: No data extracted
**Solution**: Check selectors in browser DevTools

**Problem**: Timeout errors
**Solution**: Increase `timeout` value in config

## 📞 Next Steps

1. ✅ Install dependencies
2. ✅ Run `example_books_scraper.py`
3. ✅ Read `CHEAT_SHEET.md`
4. ✅ Modify an example scraper
5. ✅ Create your first scraper
6. ✅ Read `WEB_SCRAPING_GUIDE.md` for deep dive

## 🎉 You're Ready!

Everything you need is in this package. Start with the examples, read the documentation, and practice. You'll be scraping like a pro in no time!

**Remember**: Always scrape responsibly and ethically. Respect website terms of service and rate limits.

---

**Happy Learning! 🚀**


