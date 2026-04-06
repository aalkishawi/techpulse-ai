"""
Autonomous Research Monitor.
Continuously scans configured sources for technology breakthroughs.
Handles RSS feeds, web scraping, YouTube channels, and API sources.
"""
from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any
from urllib.parse import urlparse

import feedparser
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class SourceType(str, Enum):
    RSS = "rss"
    WEBSITE = "website"
    YOUTUBE = "youtube"
    JOURNAL = "journal"
    API = "api"
    CUSTOM = "custom"


@dataclass
class DiscoveredItem:
    """A raw item discovered from a source before analysis."""
    title: str
    url: str
    source_name: str
    source_type: SourceType
    published_at: datetime | None = None
    summary: str = ""
    content: str = ""
    author: str = ""
    tags: list[str] = field(default_factory=list)
    content_hash: str = ""  # For deduplication
    metadata: dict[str, Any] = field(default_factory=dict)

    def compute_hash(self) -> str:
        """Generate a content hash for deduplication."""
        text = f"{self.title}:{self.url}:{self.summary[:200]}"
        self.content_hash = hashlib.sha256(text.encode()).hexdigest()[:16]
        return self.content_hash


# Default source list — curated high-quality tech sources
DEFAULT_SOURCES: list[dict[str, Any]] = [
    # AI/ML
    {"name": "ArXiv AI", "type": "rss", "url": "https://rss.arxiv.org/rss/cs.AI", "category": "ai_ml"},
    {"name": "ArXiv ML", "type": "rss", "url": "https://rss.arxiv.org/rss/cs.LG", "category": "ai_ml"},
    {"name": "Google AI Blog", "type": "rss", "url": "https://blog.google/technology/ai/rss/", "category": "ai_ml"},
    {"name": "OpenAI Blog", "type": "rss", "url": "https://openai.com/blog/rss.xml", "category": "ai_ml"},
    {"name": "MIT Tech Review AI", "type": "rss", "url": "https://www.technologyreview.com/topic/artificial-intelligence/feed", "category": "ai_ml"},
    # Cybersecurity
    {"name": "Krebs on Security", "type": "rss", "url": "https://krebsonsecurity.com/feed/", "category": "cybersecurity"},
    {"name": "The Hacker News", "type": "rss", "url": "https://feeds.feedburner.com/TheHackersNews", "category": "cybersecurity"},
    {"name": "Dark Reading", "type": "rss", "url": "https://www.darkreading.com/rss.xml", "category": "cybersecurity"},
    # Robotics/Drones
    {"name": "IEEE Spectrum Robotics", "type": "rss", "url": "https://spectrum.ieee.org/feeds/topic/robotics.rss", "category": "robotics"},
    {"name": "The Robot Report", "type": "rss", "url": "https://www.therobotreport.com/feed/", "category": "robotics"},
    # Quantum
    {"name": "Quantum Computing Report", "type": "rss", "url": "https://quantumcomputingreport.com/feed/", "category": "quantum_computing"},
    # General Tech
    {"name": "Ars Technica", "type": "rss", "url": "https://feeds.arstechnica.com/arstechnica/index", "category": "enterprise_it"},
    {"name": "TechCrunch", "type": "rss", "url": "https://techcrunch.com/feed/", "category": "enterprise_it"},
    {"name": "Hacker News Best", "type": "rss", "url": "https://hnrss.org/best", "category": "enterprise_it"},
]


class SourceScanner:
    """
    Scans configured sources for new items.
    Supports RSS, web scraping, YouTube, and API sources.
    """

    def __init__(self, http_timeout: float = 30.0):
        self.timeout = http_timeout

    async def scan_source(
        self,
        source_type: SourceType,
        url: str,
        name: str = "",
        config: dict[str, Any] | None = None,
        last_fetched: datetime | None = None,
    ) -> list[DiscoveredItem]:
        """Scan a single source and return new items."""
        scanners = {
            SourceType.RSS: self._scan_rss,
            SourceType.WEBSITE: self._scan_website,
            SourceType.YOUTUBE: self._scan_youtube,
        }
        scanner = scanners.get(source_type, self._scan_rss)

        try:
            items = await scanner(url, name, config or {})
            # Filter items older than last fetch
            if last_fetched:
                items = [i for i in items if not i.published_at or i.published_at > last_fetched]
            for item in items:
                item.compute_hash()
            logger.info(f"Scanned {name}: found {len(items)} new items")
            return items
        except Exception as e:
            logger.error(f"Failed to scan {name} ({url}): {e}")
            return []

    async def _scan_rss(
        self, url: str, name: str, config: dict
    ) -> list[DiscoveredItem]:
        """Fetch and parse an RSS feed."""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url)
            response.raise_for_status()

        feed = feedparser.parse(response.text)
        items = []

        for entry in feed.entries[:50]:  # Limit per scan
            published = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                from time import mktime
                published = datetime.fromtimestamp(mktime(entry.published_parsed), tz=timezone.utc)

            summary = ""
            if hasattr(entry, "summary"):
                soup = BeautifulSoup(entry.summary, "html.parser")
                summary = soup.get_text(strip=True)[:1000]

            items.append(DiscoveredItem(
                title=entry.get("title", "Untitled"),
                url=entry.get("link", ""),
                source_name=name,
                source_type=SourceType.RSS,
                published_at=published,
                summary=summary,
                author=entry.get("author", ""),
                tags=[t.get("term", "") for t in entry.get("tags", [])],
            ))

        return items

    async def _scan_website(
        self, url: str, name: str, config: dict
    ) -> list[DiscoveredItem]:
        """Scrape a website for article links. Uses CSS selectors from config."""
        async with httpx.AsyncClient(
            timeout=self.timeout,
            headers={"User-Agent": "TechPulse-AI/1.0"},
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        items = []

        # Use configured selectors or fallback to common patterns
        article_selector = config.get("article_selector", "article, .post, .entry")
        title_selector = config.get("title_selector", "h2 a, h3 a, .title a")
        base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"

        for article in soup.select(article_selector)[:20]:
            link_el = article.select_one(title_selector)
            if not link_el:
                continue

            title = link_el.get_text(strip=True)
            href = link_el.get("href", "")
            if href and not href.startswith("http"):
                href = base_url + href

            summary_el = article.select_one(config.get("summary_selector", "p, .excerpt, .summary"))
            summary = summary_el.get_text(strip=True)[:500] if summary_el else ""

            if title and href:
                items.append(DiscoveredItem(
                    title=title,
                    url=href,
                    source_name=name,
                    source_type=SourceType.WEBSITE,
                    summary=summary,
                ))

        return items

    async def _scan_youtube(
        self, url: str, name: str, config: dict
    ) -> list[DiscoveredItem]:
        """Scan YouTube channel RSS feed for new videos."""
        # YouTube channels have RSS feeds at /feeds/videos.xml?channel_id=XXXXX
        channel_id = config.get("channel_id", "")
        if not channel_id and "youtube.com" in url:
            # Try to extract channel ID from URL
            channel_id = url.split("/")[-1] if "/channel/" in url else ""

        if channel_id:
            rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        else:
            rss_url = url  # Hope it's already an RSS URL

        items = await self._scan_rss(rss_url, name, config)
        for item in items:
            item.source_type = SourceType.YOUTUBE
        return items


class DuplicateDetector:
    """
    Detects duplicate or near-duplicate items across sources.
    Uses content hashing and title similarity.
    """

    def __init__(self):
        self._seen_hashes: set[str] = set()
        self._seen_titles: list[str] = []

    def is_duplicate(self, item: DiscoveredItem) -> bool:
        """Check if an item is a duplicate of something already seen."""
        if item.content_hash in self._seen_hashes:
            return True

        # Simple title similarity check
        normalized_title = self._normalize(item.title)
        for seen in self._seen_titles:
            if self._similarity(normalized_title, seen) > 0.8:
                return True

        self._seen_hashes.add(item.content_hash)
        self._seen_titles.append(normalized_title)
        return False

    def _normalize(self, text: str) -> str:
        return text.lower().strip()

    def _similarity(self, a: str, b: str) -> float:
        """Simple Jaccard similarity on word sets."""
        words_a = set(a.split())
        words_b = set(b.split())
        if not words_a or not words_b:
            return 0.0
        intersection = words_a & words_b
        union = words_a | words_b
        return len(intersection) / len(union)


class ResearchOrchestrator:
    """
    Orchestrates the autonomous research pipeline.
    Coordinates scanning, dedup, analysis, and alerting.
    """

    def __init__(
        self,
        scanner: SourceScanner,
        dedup: DuplicateDetector,
    ):
        self.scanner = scanner
        self.dedup = dedup

    async def run_scan_cycle(
        self,
        sources: list[dict[str, Any]],
        watchlist_keywords: list[str] | None = None,
    ) -> list[DiscoveredItem]:
        """
        Run one complete scan cycle across all sources.
        Returns deduplicated, filtered items ready for analysis.
        """
        all_items: list[DiscoveredItem] = []

        for source in sources:
            items = await self.scanner.scan_source(
                source_type=SourceType(source["type"]),
                url=source["url"],
                name=source.get("name", ""),
                config=source.get("config", {}),
                last_fetched=source.get("last_fetched"),
            )
            all_items.extend(items)

        # Deduplicate
        unique_items = []
        for item in all_items:
            if not self.dedup.is_duplicate(item):
                unique_items.append(item)

        logger.info(
            f"Scan cycle: {len(all_items)} total, {len(unique_items)} unique after dedup"
        )

        # Filter by watchlist keywords if provided
        if watchlist_keywords:
            filtered = []
            keywords_lower = [k.lower() for k in watchlist_keywords]
            for item in unique_items:
                text = f"{item.title} {item.summary}".lower()
                if any(kw in text for kw in keywords_lower):
                    filtered.append(item)
            logger.info(f"Watchlist filter: {len(filtered)} items match keywords")
            return filtered

        return unique_items
