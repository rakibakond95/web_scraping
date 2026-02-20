#!/usr/bin/env python3
"""
Universal Web Scraper - Production-Ready Enterprise Solution
Supports static, dynamic, and auto modes with comprehensive features.
Author: Enterprise Scraping Solutions
Python 3.11+
"""

import argparse
import asyncio
import json
import logging
import os
import re
import sqlite3
import time
import hashlib
import random
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union, Callable
from urllib.parse import urljoin, urlparse, parse_qs, urlencode
from urllib.robotparser import RobotFileParser
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import csv
import yaml

# Core dependencies
try:
    import requests
    from bs4 import BeautifulSoup
    import httpx
    from parsel import Selector
    from lxml import html
except ImportError:
    print("Installing static scraping dependencies...")
    os.system("pip install requests beautifulsoup4 httpx parsel lxml")

try:
    from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not installed. Dynamic mode will be unavailable.")

try:
    from fake_useragent import UserAgent
    ua = UserAgent()
except ImportError:
    ua = None
    print("fake-useragent not installed. Using default user agents.")

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False

try:
    from rich.console import Console
    from rich.logging import RichHandler
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

try:
    from dateutil import parser as date_parser
    import pendulum
    DATE_PARSING_AVAILABLE = True
except ImportError:
    DATE_PARSING_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import pymongo
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False

try:
    import psycopg2
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

if RICH_AVAILABLE:
    console = Console()
    logging.getLogger().handlers[0] = RichHandler(console=console, rich_tracebacks=True)


@dataclass
class ScrapingConfig:
    """Configuration dataclass for scraper settings"""
    urls: List[str] = field(default_factory=list)
    mode: str = "auto"  # static, dynamic, auto
    output_format: str = "json"  # csv, json, jsonl, excel, sqlite, postgresql, mongodb
    output_file: Optional[str] = None
    schema: Dict[str, Dict] = field(default_factory=dict)
    pagination: Optional[Dict] = None
    login: Optional[Dict] = None
    proxies: List[str] = field(default_factory=list)
    headers: Dict[str, str] = field(default_factory=dict)
    rate_limit: float = 1.0  # requests per second
    retries: int = 3
    concurrency: int = 1
    headless: bool = True
    timeout: int = 30
    max_pages: Optional[int] = None
    respect_robots: bool = True
    user_agent_rotation: bool = True
    screenshot_on_error: bool = True
    save_html_on_error: bool = True


class RateLimiter:
    """Rate limiting with randomization and domain-specific rules"""
    
    def __init__(self, requests_per_second: float = 1.0, randomize: bool = True):
        self.rps = requests_per_second
        self.min_delay = 1.0 / requests_per_second if requests_per_second > 0 else 0
        self.randomize = randomize
        self.last_request_time = {}
        self.domain_rules = {}
    
    async def wait(self, domain: str = "default"):
        """Wait before making next request"""
        if domain not in self.last_request_time:
            self.last_request_time[domain] = 0
        
        elapsed = time.time() - self.last_request_time[domain]
        delay = self.min_delay
        
        if self.randomize:
            delay = delay * random.uniform(0.8, 1.2)
        
        if elapsed < delay:
            await asyncio.sleep(delay - elapsed)
        
        self.last_request_time[domain] = time.time()


class ProxyManager:
    """Proxy management with rotation and authentication"""
    
    def __init__(self, proxies: List[str] = None, proxy_api: Optional[Dict] = None):
        self.proxies = proxies or []
        self.proxy_api = proxy_api
        self.current_index = 0
        self.failed_proxies = set()
    
    def get_proxy(self) -> Optional[Dict]:
        """Get next proxy in rotation"""
        if not self.proxies:
            return None
        
        attempts = 0
        while attempts < len(self.proxies):
            proxy = self.proxies[self.current_index % len(self.proxies)]
            self.current_index += 1
            
            if proxy not in self.failed_proxies:
                return self._parse_proxy(proxy)
            
            attempts += 1
        
        # Reset failed proxies if all failed
        self.failed_proxies.clear()
        return self._parse_proxy(self.proxies[0])
    
    def _parse_proxy(self, proxy_str: str) -> Dict:
        """Parse proxy string into dict format"""
        if "://" in proxy_str:
            parts = proxy_str.split("://")
            scheme = parts[0]
            rest = parts[1]
        else:
            scheme = "http"
            rest = proxy_str
        
        if "@" in rest:
            auth, host = rest.rsplit("@", 1)
            username, password = auth.split(":")
            return {
                "server": f"{scheme}://{host}",
                "username": username,
                "password": password
            }
        else:
            return {"server": f"{scheme}://{rest}"}
    
    def mark_failed(self, proxy: str):
        """Mark proxy as failed"""
        self.failed_proxies.add(proxy)


class RobotsTxtChecker:
    """Check robots.txt compliance"""
    
    def __init__(self, respect_robots: bool = True):
        self.respect_robots = respect_robots
        self.parsers = {}
    
    def can_fetch(self, url: str, user_agent: str = "*") -> bool:
        """Check if URL can be fetched according to robots.txt"""
        if not self.respect_robots:
            return True
        
        parsed = urlparse(url)
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        
        if base_url not in self.parsers:
            rp = RobotFileParser()
            robots_url = urljoin(base_url, "/robots.txt")
            try:
                rp.set_url(robots_url)
                rp.read()
                self.parsers[base_url] = rp
            except Exception as e:
                logger.warning(f"Could not fetch robots.txt for {base_url}: {e}")
                self.parsers[base_url] = None
        
        parser = self.parsers.get(base_url)
        if parser is None:
            return True
        
        return parser.can_fetch(user_agent, url)


class DataCleaner:
    """Data cleaning and normalization utilities"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Strip HTML and normalize whitespace"""
        if not text:
            return ""
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', str(text))
        # Normalize whitespace
        text = ' '.join(text.split())
        return text.strip()
    
    @staticmethod
    def parse_price(text: str) -> Optional[float]:
        """Extract price from text"""
        if not text:
            return None
        # Remove currency symbols and extract number
        price_str = re.sub(r'[^\d.,]', '', str(text))
        price_str = price_str.replace(',', '')
        try:
            return float(price_str)
        except ValueError:
            return None
    
    @staticmethod
    def parse_date(text: str) -> Optional[str]:
        """Parse date string to ISO format"""
        if not text:
            return None
        
        if DATE_PARSING_AVAILABLE:
            try:
                dt = date_parser.parse(text)
                return dt.isoformat()
            except:
                try:
                    dt = pendulum.parse(text)
                    return dt.to_iso8601_string()
                except:
                    pass
        
        return text.strip()
    
    @staticmethod
    def extract_list(selector_result) -> List[str]:
        """Extract list from selector"""
        if isinstance(selector_result, list):
            return [DataCleaner.clean_text(item) for item in selector_result]
        return [DataCleaner.clean_text(selector_result)]


class StaticEngine:
    """Static HTML scraping engine using requests + BeautifulSoup + parsel"""
    
    def __init__(self, config: ScrapingConfig):
        self.config = config
        self.session = requests.Session()
        self.rate_limiter = RateLimiter(config.rate_limit)
        self.proxy_manager = ProxyManager(config.proxies)
        self.robots_checker = RobotsTxtChecker(config.respect_robots)
        self._setup_session()
    
    def _setup_session(self):
        """Setup HTTP session with headers"""
        headers = self.config.headers.copy()
        
        if self.config.user_agent_rotation and ua:
            headers['User-Agent'] = ua.random
        elif 'User-Agent' not in headers:
            headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        
        self.session.headers.update(headers)
    
    async def fetch(self, url: str) -> Optional[str]:
        """Fetch URL and return HTML content"""
        domain = urlparse(url).netloc
        await self.rate_limiter.wait(domain)
        
        if not self.robots_checker.can_fetch(url, self.session.headers.get('User-Agent', '*')):
            logger.warning(f"robots.txt disallows: {url}")
            return None
        
        proxy = self.proxy_manager.get_proxy()
        proxies_dict = None
        if proxy:
            proxies_dict = {
                "http": proxy.get("server"),
                "https": proxy.get("server")
            }
        
        for attempt in range(self.config.retries):
            try:
                response = self.session.get(
                    url,
                    timeout=self.config.timeout,
                    proxies=proxies_dict,
                    allow_redirects=True
                )
                response.raise_for_status()
                return response.text
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < self.config.retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed to fetch {url} after {self.config.retries} attempts")
                    return None
        
        return None
    
    def parse(self, html_content: str, schema: Dict) -> Dict:
        """Parse HTML using schema"""
        soup = BeautifulSoup(html_content, 'lxml')
        selector = Selector(html_content)
        result = {}
        
        for field_name, field_config in schema.items():
            selector_str = field_config.get('selector', '')
            field_type = field_config.get('type', 'text')
            regex = field_config.get('regex')
            default = field_config.get('default')
            
            try:
                # Try CSS selector first
                if '::' in selector_str:
                    # Parsel CSS selector with attribute extraction
                    elements = selector.css(selector_str).getall()
                elif selector_str.startswith('//') or selector_str.startswith('.//'):
                    # XPath selector
                    elements = selector.xpath(selector_str).getall()
                else:
                    # CSS selector
                    elements = selector.css(selector_str).getall()
                
                if not elements and default is not None:
                    value = default
                elif not elements:
                    value = None
                elif field_type == 'list':
                    value = DataCleaner.extract_list(elements)
                else:
                    raw_value = elements[0] if elements else ""
                    value = DataCleaner.clean_text(raw_value)
                
                # Apply regex if provided
                if regex and value:
                    match = re.search(regex, str(value))
                    value = match.group(1) if match else value
                
                # Type conversion
                if field_type == 'int' and value:
                    try:
                        value = int(re.sub(r'[^\d]', '', str(value)))
                    except:
                        value = None
                elif field_type == 'float' and value:
                    try:
                        value = float(re.sub(r'[^\d.]', '', str(value)))
                    except:
                        value = None
                elif field_type == 'price' and value:
                    value = DataCleaner.parse_price(str(value))
                elif field_type == 'date' and value:
                    value = DataCleaner.parse_date(str(value))
                
                result[field_name] = value
            except Exception as e:
                logger.warning(f"Error parsing field {field_name}: {e}")
                result[field_name] = default
        
        return result


class DynamicEngine:
    """Dynamic scraping engine using Playwright for JS-heavy sites"""
    
    def __init__(self, config: ScrapingConfig):
        self.config = config
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright = None
        self.rate_limiter = RateLimiter(config.rate_limit)
        self.proxy_manager = ProxyManager(config.proxies)
        self.robots_checker = RobotsTxtChecker(config.respect_robots)
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    async def start(self):
        """Start browser instance"""
        if not PLAYWRIGHT_AVAILABLE:
            raise RuntimeError("Playwright not installed. Install with: pip install playwright && playwright install")
        
        self.playwright = await async_playwright().start()
        
        proxy = self.proxy_manager.get_proxy()
        browser_args = {
            'headless': self.config.headless,
        }
        
        if proxy:
            browser_args['proxy'] = proxy
        
        # Use chromium with stealth settings
        self.browser = await self.playwright.chromium.launch(**browser_args)
        
        context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent=self._get_user_agent()
        )
        
        self.page = await context.new_page()
        
        # Add stealth scripts
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = {runtime: {}};
            Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
        """)
    
    async def close(self):
        """Close browser instance"""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    def _get_user_agent(self) -> str:
        """Get user agent"""
        if self.config.user_agent_rotation and ua:
            return ua.random
        return self.config.headers.get('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    async def fetch(self, url: str) -> Optional[str]:
        """Fetch URL and return HTML content"""
        domain = urlparse(url).netloc
        await self.rate_limiter.wait(domain)
        
        if not self.robots_checker.can_fetch(url, self._get_user_agent()):
            logger.warning(f"robots.txt disallows: {url}")
            return None
        
        if not self.page:
            await self.start()
        
        for attempt in range(self.config.retries):
            try:
                response = await self.page.goto(url, wait_until='networkidle', timeout=self.config.timeout * 1000)
                
                if response and response.status >= 400:
                    logger.warning(f"HTTP {response.status} for {url}")
                    if attempt < self.config.retries - 1:
                        await asyncio.sleep(2 ** attempt)
                        continue
                
                # Wait for content to load
                await self.page.wait_for_timeout(1000)
                
                # Handle infinite scroll if needed
                if self.config.pagination and self.config.pagination.get('infinite_scroll'):
                    await self._handle_infinite_scroll()
                
                content = await self.page.content()
                return content
            except PlaywrightTimeout:
                logger.warning(f"Timeout on attempt {attempt + 1} for {url}")
                if attempt < self.config.retries - 1:
                    await asyncio.sleep(2 ** attempt)
                else:
                    if self.config.screenshot_on_error:
                        await self.page.screenshot(path=f"error_{int(time.time())}.png")
                    return None
            except Exception as e:
                logger.error(f"Error fetching {url}: {e}")
                if attempt < self.config.retries - 1:
                    await asyncio.sleep(2 ** attempt)
                else:
                    if self.config.screenshot_on_error:
                        await self.page.screenshot(path=f"error_{int(time.time())}.png")
                    return None
        
        return None
    
    async def _handle_infinite_scroll(self):
        """Handle infinite scroll pagination"""
        scroll_config = self.config.pagination.get('infinite_scroll', {})
        max_scrolls = scroll_config.get('max_scrolls', 10)
        scroll_delay = scroll_config.get('scroll_delay', 2000)
        
        for i in range(max_scrolls):
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await self.page.wait_for_timeout(scroll_delay)
            
            # Check if new content loaded
            if scroll_config.get('wait_for_selector'):
                try:
                    await self.page.wait_for_selector(scroll_config['wait_for_selector'], timeout=3000)
                except:
                    break
    
    def parse(self, html_content: str, schema: Dict) -> Dict:
        """Parse HTML using schema (same as StaticEngine)"""
        selector = Selector(html_content)
        result = {}
        
        for field_name, field_config in schema.items():
            selector_str = field_config.get('selector', '')
            field_type = field_config.get('type', 'text')
            regex = field_config.get('regex')
            default = field_config.get('default')
            
            try:
                if '::' in selector_str:
                    elements = selector.css(selector_str).getall()
                elif selector_str.startswith('//') or selector_str.startswith('.//'):
                    elements = selector.xpath(selector_str).getall()
                else:
                    elements = selector.css(selector_str).getall()
                
                if not elements and default is not None:
                    value = default
                elif not elements:
                    value = None
                elif field_type == 'list':
                    value = DataCleaner.extract_list(elements)
                else:
                    raw_value = elements[0] if elements else ""
                    value = DataCleaner.clean_text(raw_value)
                
                if regex and value:
                    match = re.search(regex, selector_str)
                    value = match.group(1) if match else value
                
                if field_type == 'int' and value:
                    try:
                        value = int(re.sub(r'[^\d]', '', str(value)))
                    except:
                        value = None
                elif field_type == 'float' and value:
                    try:
                        value = float(re.sub(r'[^\d.]', '', str(value)))
                    except:
                        value = None
                elif field_type == 'price' and value:
                    value = DataCleaner.parse_price(str(value))
                elif field_type == 'date' and value:
                    value = DataCleaner.parse_date(str(value))
                
                result[field_name] = value
            except Exception as e:
                logger.warning(f"Error parsing field {field_name}: {e}")
                result[field_name] = default
        
        return result


class DataPipeline:
    """Data pipeline for processing, deduplication, and export"""
    
    def __init__(self, config: ScrapingConfig):
        self.config = config
        self.data = []
        self.seen_hashes = set()
        self.exporters = {
            'csv': self._export_csv,
            'json': self._export_json,
            'jsonl': self._export_jsonl,
            'excel': self._export_excel,
            'sqlite': self._export_sqlite,
            'postgresql': self._export_postgresql,
            'mongodb': self._export_mongodb
        }
    
    def add_item(self, item: Dict, key_fields: List[str] = None) -> bool:
        """Add item to pipeline with optional deduplication"""
        if key_fields:
            # Create hash from key fields
            key_values = [str(item.get(k, '')) for k in key_fields]
            item_hash = hashlib.md5('|'.join(key_values).encode()).hexdigest()
            
            if item_hash in self.seen_hashes:
                return False  # Duplicate
            
            self.seen_hashes.add(item_hash)
        
        self.data.append(item)
        return True
    
    def export(self, output_file: Optional[str] = None):
        """Export data to specified format"""
        output_file = output_file or self.config.output_file
        if not output_file:
            output_file = f"scraped_data.{self.config.output_format}"
        
        exporter = self.exporters.get(self.config.output_format)
        if exporter:
            exporter(output_file)
        else:
            logger.error(f"Unsupported output format: {self.config.output_format}")
    
    def _export_csv(self, filename: str):
        """Export to CSV"""
        if not self.data:
            logger.warning("No data to export")
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.data[0].keys())
            writer.writeheader()
            writer.writerows(self.data)
        logger.info(f"Exported {len(self.data)} items to {filename}")
    
    def _export_json(self, filename: str):
        """Export to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        logger.info(f"Exported {len(self.data)} items to {filename}")
    
    def _export_jsonl(self, filename: str):
        """Export to JSONL (one JSON object per line)"""
        with open(filename, 'w', encoding='utf-8') as f:
            for item in self.data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        logger.info(f"Exported {len(self.data)} items to {filename}")
    
    def _export_excel(self, filename: str):
        """Export to Excel"""
        if not PANDAS_AVAILABLE:
            logger.error("pandas not installed. Install with: pip install pandas openpyxl")
            return
        
        df = pd.DataFrame(self.data)
        df.to_excel(filename, index=False)
        logger.info(f"Exported {len(self.data)} items to {filename}")
    
    def _export_sqlite(self, filename: str):
        """Export to SQLite"""
        if not self.data:
            return
        
        conn = sqlite3.connect(filename)
        df = pd.DataFrame(self.data) if PANDAS_AVAILABLE else None
        
        if df is not None:
            df.to_sql('scraped_data', conn, if_exists='replace', index=False)
        else:
            # Manual SQLite export
            cursor = conn.cursor()
            keys = list(self.data[0].keys())
            columns = ', '.join([f'"{k}" TEXT' for k in keys])
            cursor.execute(f'CREATE TABLE IF NOT EXISTS scraped_data ({columns})')
            
            placeholders = ', '.join(['?' for _ in keys])
            for item in self.data:
                values = [str(item.get(k, '')) for k in keys]
                cursor.execute(f'INSERT INTO scraped_data VALUES ({placeholders})', values)
            
            conn.commit()
        
        conn.close()
        logger.info(f"Exported {len(self.data)} items to {filename}")
    
    def _export_postgresql(self, filename: str):
        """Export to PostgreSQL"""
        if not POSTGRES_AVAILABLE:
            logger.error("psycopg2 not installed. Install with: pip install psycopg2-binary")
            return
        
        # filename should be connection string or config file
        # This is a simplified version
        logger.warning("PostgreSQL export requires connection string configuration")
    
    def _export_mongodb(self, filename: str):
        """Export to MongoDB"""
        if not MONGODB_AVAILABLE:
            logger.error("pymongo not installed. Install with: pip install pymongo")
            return
        
        # filename should be connection string
        logger.warning("MongoDB export requires connection string configuration")


class UniversalScraper:
    """Main scraper class that orchestrates everything"""
    
    def __init__(self, config: ScrapingConfig):
        self.config = config
        self.static_engine = StaticEngine(config) if config.mode in ['static', 'auto'] else None
        self.dynamic_engine = DynamicEngine(config) if config.mode in ['dynamic', 'auto'] else None
        self.data_pipeline = DataPipeline(config)
    
    def _detect_js_requirement(self, html_content: str) -> bool:
        """Detect if page requires JavaScript"""
        js_indicators = [
            'react', 'vue', 'angular', '__NEXT_DATA__',
            'data-reactroot', 'ng-app', 'v-if'
        ]
        html_lower = html_content.lower()
        return any(indicator in html_lower for indicator in js_indicators)
    
    async def scrape_url(self, url: str) -> List[Dict]:
        """Scrape a single URL"""
        html_content = None
        engine = None
        
        # Choose engine based on mode
        if self.config.mode == 'static':
            html_content = await self.static_engine.fetch(url)
            engine = self.static_engine
        elif self.config.mode == 'dynamic':
            async with self.dynamic_engine:
                html_content = await self.dynamic_engine.fetch(url)
                engine = self.dynamic_engine
        elif self.config.mode == 'auto':
            # Try static first
            html_content = await self.static_engine.fetch(url)
            
            # Check if JS is needed
            if html_content and self._detect_js_requirement(html_content):
                logger.info(f"JS detected for {url}, switching to dynamic mode")
                async with self.dynamic_engine:
                    html_content = await self.dynamic_engine.fetch(url)
                    engine = self.dynamic_engine
            else:
                engine = self.static_engine
        
        if not html_content:
            logger.error(f"Failed to fetch content from {url}")
            return []
        
        # Parse content
        if not engine:
            logger.error("No engine available")
            return []
        
        # Handle pagination
        items = []
        if self.config.pagination:
            items = await self._handle_pagination(url, engine, html_content)
        else:
            # Single page scrape
            item = engine.parse(html_content, self.config.schema)
            if item:
                items.append(item)
        
        return items
    
    async def _handle_pagination(self, start_url: str, engine, initial_html: str) -> List[Dict]:
        """Handle pagination"""
        items = []
        current_url = start_url
        page_count = 0
        
        pagination_config = self.config.pagination
        
        while current_url and (not self.config.max_pages or page_count < self.config.max_pages):
            # Parse current page
            html_content = initial_html if page_count == 0 else await engine.fetch(current_url)
            if not html_content:
                break
            
            # Extract items from page (assuming multiple items per page)
            selector = Selector(html_content)
            item_selectors = pagination_config.get('item_selector', 'body')
            
            if item_selectors != 'body':
                # Multiple items per page
                item_elements = selector.css(item_selectors).getall()
                for item_html in item_elements:
                    item = engine.parse(item_html, self.config.schema)
                    if item:
                        items.append(item)
            else:
                # Single item per page
                item = engine.parse(html_content, self.config.schema)
                if item:
                    items.append(item)
            
            # Find next page
            next_url = None
            pagination_type = pagination_config.get('type', 'next')
            
            if pagination_type == 'next':
                next_selector = pagination_config.get('next_page_selector', 'a.next')
                selector_obj = Selector(html_content)
                next_link = selector_obj.css(next_selector).get()
                if next_link:
                    next_url = urljoin(current_url, next_link)
            elif pagination_type == 'page_param':
                page_param = pagination_config.get('page_param', 'page')
                current_page = page_count + 1
                parsed = urlparse(current_url)
                query = parse_qs(parsed.query)
                query[page_param] = [str(current_page + 1)]
                next_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{urlencode(query)}"
            elif pagination_type == 'numbered':
                # Numbered pages like /page/1, /page/2
                base_url = pagination_config.get('base_url', start_url)
                next_page = page_count + 2
                next_url = f"{base_url.rstrip('/')}/page/{next_page}/"
            
            if not next_url or next_url == current_url:
                break
            
            current_url = next_url
            page_count += 1
            initial_html = None  # Reset after first page
        
        return items
    
    async def scrape(self):
        """Main scraping method"""
        urls = self._expand_urls(self.config.urls)
        
        if TQDM_AVAILABLE:
            progress = tqdm(total=len(urls), desc="Scraping")
        else:
            progress = None
        
        for url in urls:
            try:
                items = await self.scrape_url(url)
                for item in items:
                    self.data_pipeline.add_item(item)
                if progress:
                    progress.update(1)
            except Exception as e:
                logger.error(f"Error scraping {url}: {e}")
                if progress:
                    progress.update(1)
        
        if progress:
            progress.close()
        
        # Export data
        self.data_pipeline.export()
        logger.info(f"Scraping complete. Total items: {len(self.data_pipeline.data)}")
    
    def _expand_urls(self, urls: List[str]) -> List[str]:
        """Expand URLs from sitemaps or patterns"""
        expanded = []
        for url in urls:
            if url.endswith('sitemap.xml'):
                # Parse sitemap
                try:
                    response = requests.get(url, timeout=30)
                    soup = BeautifulSoup(response.content, 'xml')
                    locs = soup.find_all('loc')
                    expanded.extend([loc.text for loc in locs])
                except Exception as e:
                    logger.error(f"Error parsing sitemap {url}: {e}")
                    expanded.append(url)
            else:
                expanded.append(url)
        return expanded


def load_config(config_file: str) -> Dict:
    """Load configuration from YAML or JSON file"""
    path = Path(config_file)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_file}")
    
    with open(path, 'r', encoding='utf-8') as f:
        if path.suffix in ['.yaml', '.yml']:
            return yaml.safe_load(f)
        elif path.suffix == '.json':
            return json.load(f)
        else:
            raise ValueError(f"Unsupported config file format: {path.suffix}")


def create_config_from_args(args) -> ScrapingConfig:
    """Create ScrapingConfig from argparse arguments"""
    config_dict = {}
    
    if args.config:
        config_dict = load_config(args.config)
    
    # Override with CLI args
    if args.url:
        config_dict['urls'] = [args.url] if isinstance(args.url, str) else args.url
    if args.urls:
        config_dict['urls'] = args.urls
    if args.mode:
        config_dict['mode'] = args.mode
    if args.output:
        config_dict['output_file'] = args.output
        config_dict['output_format'] = Path(args.output).suffix[1:] if Path(args.output).suffix else 'json'
    if args.schema:
        if isinstance(args.schema, str):
            config_dict['schema'] = json.loads(args.schema)
        else:
            config_dict['schema'] = args.schema
    if args.pagination:
        if isinstance(args.pagination, str):
            config_dict['pagination'] = json.loads(args.pagination)
        else:
            config_dict['pagination'] = args.pagination
    if args.proxies:
        config_dict['proxies'] = args.proxies
    if args.rate_limit:
        config_dict['rate_limit'] = args.rate_limit
    if args.concurrency:
        config_dict['concurrency'] = args.concurrency
    if args.max_pages:
        config_dict['max_pages'] = args.max_pages
    if args.headless is not None:
        config_dict['headless'] = args.headless
    
    return ScrapingConfig(**config_dict)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Universal Web Scraper - Production-ready scraping solution',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--url', type=str, help='Target URL to scrape')
    parser.add_argument('--urls', nargs='+', help='Multiple URLs to scrape')
    parser.add_argument('--mode', choices=['static', 'dynamic', 'auto'], default='auto',
                       help='Scraping mode (default: auto)')
    parser.add_argument('--output', '-o', type=str, help='Output file path')
    parser.add_argument('--schema', type=str, help='Data schema as JSON string')
    parser.add_argument('--pagination', type=str, help='Pagination config as JSON string')
    parser.add_argument('--config', '-c', type=str, help='Config file (YAML or JSON)')
    parser.add_argument('--proxies', nargs='+', help='List of proxy URLs')
    parser.add_argument('--rate-limit', type=float, default=1.0, help='Requests per second')
    parser.add_argument('--concurrency', type=int, default=1, help='Concurrent requests')
    parser.add_argument('--max-pages', type=int, help='Maximum pages to scrape')
    parser.add_argument('--headless', action='store_true', default=True, help='Run browser in headless mode')
    parser.add_argument('--no-headless', dest='headless', action='store_false', help='Run browser with GUI')
    
    args = parser.parse_args()
    
    # Create config
    config = create_config_from_args(args)
    
    if not config.urls:
        parser.error("Must provide --url, --urls, or --config with URLs")
    
    if not config.schema:
        parser.error("Must provide --schema or --config with schema")
    
    # Run scraper
    scraper = UniversalScraper(config)
    asyncio.run(scraper.scrape())


if __name__ == '__main__':
    main()

