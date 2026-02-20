#!/usr/bin/env python3
"""
Universal Web Scraper Template - Production Ready for Fiverr/Upwork ($50-$300/gig)

INSTALLATION:
    pip install playwright pandas loguru pyyaml fake-useragent
    playwright install chromium

USAGE: Update config dict at bottom with client's URL/selectors, then run.
All customization points marked with: ← CHANGE THIS FOR CLIENT
"""

import time, random, json, csv
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse, parse_qs, urlencode

try:
    from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeout
except ImportError:
    raise RuntimeError("Install: pip install playwright && playwright install chromium")

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    from loguru import logger
    logger.remove()
    logger.add("scraper.log", rotation="10 MB", level="INFO")
    logger.add(lambda msg: print(msg, end=""), level="INFO", colorize=True)
except ImportError:
    import logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logger = logging.getLogger(__name__)

try:
    from fake_useragent import UserAgent
    ua = UserAgent()
except ImportError:
    ua = None


@dataclass
class ScraperConfig:
    """Configuration - customize per client gig"""
    url: str  # ← CHANGE THIS: Starting URL
    selectors: Dict[str, str]  # ← CHANGE THIS: {"field_name": "CSS/XPath selector"}
    output_file: str = "scraped_data.csv"  # ← CHANGE THIS
    output_format: str = "csv"  # csv, json, excel
    pagination_type: Optional[str] = None  # "next_button", "infinite_scroll", "page_param", None
    next_button_selector: Optional[str] = None  # ← CHANGE THIS: CSS for next button
    page_param_name: str = "page"  # ← CHANGE THIS: URL param (?page=1)
    max_pages: int = 10  # ← CHANGE THIS
    item_container_selector: Optional[str] = None  # ← CHANGE THIS: Container for each item
    headless: bool = True  # False = see browser (debugging)
    timeout: int = 30000  # ms
    delay_min: float = 1.0  # seconds
    delay_max: float = 3.0  # seconds
    rate_limit: float = 2.0  # requests/second
    retries: int = 3
    proxies: List[str] = field(default_factory=list)  # ← CHANGE THIS: ["http://proxy:port"]
    login_url: Optional[str] = None  # ← CHANGE THIS
    login_username: Optional[str] = None  # ← CHANGE THIS
    login_password: Optional[str] = None  # ← CHANGE THIS
    login_username_selector: str = 'input[name="username"], input[type="email"]'  # ← CHANGE THIS
    login_password_selector: str = 'input[name="password"], input[type="password"]'  # ← CHANGE THIS
    login_submit_selector: str = 'button[type="submit"], input[type="submit"]'  # ← CHANGE THIS
    cookies: Optional[List[Dict]] = None  # ← CHANGE THIS: Pre-loaded cookies


class UniversalScraper:
    """Universal scraper - handles 99% of freelance scraping gigs"""
    
    def __init__(self, config: ScraperConfig):
        self.config = config
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright = None
        self.data: List[Dict] = []
        self.proxy_index = 0
        self.last_request = 0
        logger.info(f"Initializing scraper: {config.url}")
    
    def _get_ua(self) -> str:
        """Random user agent"""
        if ua:
            return ua.random
        return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
    
    def _get_proxy(self) -> Optional[Dict]:
        """Get next proxy in rotation"""
        if not self.config.proxies:
            return None
        proxy_str = self.config.proxies[self.proxy_index % len(self.config.proxies)]
        self.proxy_index += 1
        if "://" in proxy_str:
            scheme, rest = proxy_str.split("://", 1)
        else:
            scheme, rest = "http", proxy_str
        if "@" in rest:
            auth, server = rest.rsplit("@", 1)
            user, pwd = auth.split(":")
            return {"server": f"{scheme}://{server}", "username": user, "password": pwd}
        return {"server": f"{scheme}://{rest}"}
    
    def _rate_limit(self):
        """Human-like delay with rate limiting"""
        elapsed = time.time() - self.last_request
        min_delay = 1.0 / self.config.rate_limit if self.config.rate_limit > 0 else 0
        delay = max(random.uniform(self.config.delay_min, self.config.delay_max), min_delay - elapsed)
        if delay > 0:
            time.sleep(delay)
        self.last_request = time.time()
    
    def _init_browser(self):
        """Initialize browser with stealth settings"""
        self.playwright = sync_playwright().start()
        launch_opts = {
            "headless": self.config.headless,
            "args": ["--disable-blink-features=AutomationControlled", "--disable-dev-shm-usage", "--no-sandbox"]
        }
        proxy = self._get_proxy()
        if proxy:
            launch_opts["proxy"] = proxy
        self.browser = self.playwright.chromium.launch(**launch_opts)
        context = self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent=self._get_ua(),
            locale="en-US",
            timezone_id="America/New_York"
        )
        if self.config.cookies:
            context.add_cookies(self.config.cookies)
        self.page = context.new_page()
        # Stealth: Remove webdriver detection
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = {runtime: {}};
            Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
        """)
        logger.info("Browser initialized")
    
    def _login(self):
        """Handle login if configured"""
        if not self.config.login_url:
            return
        logger.info(f"Logging in: {self.config.login_url}")
        try:
            self.page.goto(self.config.login_url, wait_until="networkidle", timeout=self.config.timeout)
            time.sleep(random.uniform(1, 2))
            if self.config.login_username:
                self.page.locator(self.config.login_username_selector).first.fill(self.config.login_username)
                time.sleep(random.uniform(0.5, 1))
            if self.config.login_password:
                self.page.locator(self.config.login_password_selector).first.fill(self.config.login_password)
                time.sleep(random.uniform(0.5, 1))
            self.page.locator(self.config.login_submit_selector).first.click()
            self.page.wait_for_load_state("networkidle", timeout=self.config.timeout)
            logger.info("Login successful")
        except Exception as e:
            logger.error(f"Login failed: {e}")
            raise
    
    def _extract_field(self, container, selector: str, field_name: str) -> Optional[str]:
        """Extract field value using CSS/XPath selector"""
        try:
            if selector.startswith("//") or selector.startswith(".//"):
                element = container.locator(f"xpath={selector}").first
            else:
                element = container.locator(selector).first
            text = element.inner_text(timeout=2000) if element.count() > 0 else None
            if not text:
                if "::attr(" in selector:
                    attr = selector.split("::attr(")[1].rstrip(")")
                    text = element.get_attribute(attr) if element.count() > 0 else None
                else:
                    for attr in ["href", "src", "data-id", "data-url"]:
                        text = element.get_attribute(attr) if element.count() > 0 else None
                        if text:
                            break
            return text.strip() if text else None
        except:
            return None
    
    def _scrape_page(self, url: str) -> List[Dict]:
        """Scrape single page, return list of items"""
        self._rate_limit()
        logger.info(f"Scraping: {url}")
        for attempt in range(self.config.retries):
            try:
                self.page.goto(url, wait_until="networkidle", timeout=self.config.timeout)
                time.sleep(random.uniform(1, 2))  # Wait for JS
                items = []
                if self.config.item_container_selector:
                    # Multiple items per page
                    containers = self.page.locator(self.config.item_container_selector).all()
                    logger.info(f"Found {len(containers)} items")
                    for container in containers:
                        item = {name: self._extract_field(container, sel, name) 
                               for name, sel in self.config.selectors.items()}
                        items.append(item)
                else:
                    # Single item (detail page)
                    item = {name: self._extract_field(self.page, sel, name) 
                           for name, sel in self.config.selectors.items()}
                    items.append(item)
                return items
            except PlaywrightTimeout:
                if attempt < self.config.retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    logger.error(f"Timeout after {self.config.retries} attempts")
                    return []
            except Exception as e:
                logger.error(f"Error: {e}")
                if attempt < self.config.retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    return []
        return []
    
    def _handle_pagination(self):
        """Handle pagination: next_button, infinite_scroll, or page_param"""
        if not self.config.pagination_type:
            self.data.extend(self._scrape_page(self.config.url))
            return
        current_url = self.config.url
        page_count = 0
        while page_count < self.config.max_pages:
            items = self._scrape_page(current_url)
            if not items:
                break
            self.data.extend(items)
            page_count += 1
            logger.info(f"Page {page_count}/{self.config.max_pages} - Total: {len(self.data)}")
            next_url = None
            if self.config.pagination_type == "next_button":
                try:
                    btn = self.page.locator(self.config.next_button_selector).first
                    if btn.is_visible(timeout=2000):
                        next_url = btn.get_attribute("href")
                        if not next_url or next_url == "#":
                            btn.click()
                            self.page.wait_for_load_state("networkidle", timeout=self.config.timeout)
                            next_url = self.page.url
                        else:
                            next_url = urljoin(current_url, next_url)
                    else:
                        break
                except:
                    break
            elif self.config.pagination_type == "infinite_scroll":
                self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(2)
                new_count = self.page.locator(self.config.item_container_selector).count()
                if new_count <= len(items):
                    break
                next_url = current_url
            elif self.config.pagination_type == "page_param":
                parsed = urlparse(current_url)
                query = parse_qs(parsed.query)
                query[self.config.page_param_name] = [str(page_count + 1)]
                next_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{urlencode(query, doseq=True)}"
            if not next_url or next_url == current_url:
                break
            current_url = next_url
    
    def _export_data(self):
        """Export to CSV, JSON, or Excel"""
        if not self.data:
            logger.warning("No data to export")
            return
        logger.info(f"Exporting {len(self.data)} items to {self.config.output_file}")
        if self.config.output_format == "csv":
            if pd:
                pd.DataFrame(self.data).to_csv(self.config.output_file, index=False)
            else:
                with open(self.config.output_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=self.data[0].keys())
                    writer.writeheader()
                    writer.writerows(self.data)
        elif self.config.output_format == "json":
            with open(self.config.output_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        elif self.config.output_format == "excel":
            if pd:
                pd.DataFrame(self.data).to_excel(self.config.output_file, index=False)
            else:
                logger.error("pandas required for Excel. Install: pip install pandas openpyxl")
        logger.info(f"✅ Export complete: {self.config.output_file}")
    
    def run(self):
        """Main execution"""
        try:
            self._init_browser()
            if self.config.login_url:
                self._login()
            self._handle_pagination()
            self._export_data()
            logger.info(f"✅ Complete! Total items: {len(self.data)}")
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            raise
        finally:
            if self.page:
                self.page.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()


# ============================================================================
# EXAMPLE USAGE - Copy and customize for each client gig
# ============================================================================

if __name__ == "__main__":
    
    # EXAMPLE 1: E-commerce Products (Amazon/Shopify style)
    config1 = ScraperConfig(
        url="https://books.toscrape.com/",  # ← CHANGE THIS
        selectors={
            "title": "h3 a::attr(title)",  # ← CHANGE THIS
            "price": ".price_color",  # ← CHANGE THIS
            "rating": ".star-rating::attr(class)",  # ← CHANGE THIS
            "url": "h3 a::attr(href)",  # ← CHANGE THIS
            "image": "img::attr(src)",  # ← CHANGE THIS
        },
        output_file="products.csv",
        pagination_type="next_button",  # ← CHANGE THIS
        next_button_selector="li.next a",  # ← CHANGE THIS
        item_container_selector="article.product_pod",  # ← CHANGE THIS
        max_pages=5
    )
    # scraper = UniversalScraper(config1)
    # scraper.run()
    
    # EXAMPLE 2: Job Listings (Indeed/LinkedIn style)
    config2 = ScraperConfig(
        url="https://example-jobs.com/search?q=python",  # ← CHANGE THIS
        selectors={
            "job_title": ".job-title",  # ← CHANGE THIS
            "company": ".company-name",  # ← CHANGE THIS
            "location": ".location",  # ← CHANGE THIS
            "salary": ".salary",  # ← CHANGE THIS
        },
        output_file="jobs.xlsx",
        output_format="excel",
        pagination_type="page_param",  # ← CHANGE THIS
        page_param_name="page",  # ← CHANGE THIS
        item_container_selector=".job-listing",  # ← CHANGE THIS
        max_pages=20
    )
    # scraper = UniversalScraper(config2)
    # scraper.run()
    
    # EXAMPLE 3: Real Estate (infinite scroll)
    config3 = ScraperConfig(
        url="https://example-realestate.com/listings",  # ← CHANGE THIS
        selectors={
            "address": ".address",  # ← CHANGE THIS
            "price": ".price",  # ← CHANGE THIS
            "bedrooms": ".bedrooms",  # ← CHANGE THIS
            "bathrooms": ".bathrooms",  # ← CHANGE THIS
        },
        output_file="real_estate.json",
        output_format="json",
        pagination_type="infinite_scroll",  # ← CHANGE THIS
        item_container_selector=".property-card",  # ← CHANGE THIS
        max_pages=50
    )
    # scraper = UniversalScraper(config3)
    # scraper.run()
    
    # EXAMPLE 4: With Login
    config4 = ScraperConfig(
        url="https://example-members-only.com/data",  # ← CHANGE THIS
        selectors={"data_field": ".data-value"},  # ← CHANGE THIS
        output_file="members_data.csv",
        login_url="https://example-members-only.com/login",  # ← CHANGE THIS
        login_username="client_username",  # ← CHANGE THIS
        login_password="client_password",  # ← CHANGE THIS
        login_username_selector='input[name="email"]',  # ← CHANGE THIS
        login_password_selector='input[name="password"]',  # ← CHANGE THIS
        login_submit_selector='button[type="submit"]'  # ← CHANGE THIS
    )
    # scraper = UniversalScraper(config4)
    # scraper.run()
