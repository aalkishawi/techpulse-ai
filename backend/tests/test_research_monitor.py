"""Tests for the autonomous research monitor."""
from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.research.monitor import (
    DiscoveredItem,
    DuplicateDetector,
    ResearchOrchestrator,
    SourceScanner,
    SourceType,
)


SAMPLE_RSS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Test Feed</title>
    <link>https://example.com</link>
    <item>
      <title>New AI Model Released</title>
      <link>https://example.com/ai-model</link>
      <description>A powerful new AI model has been released.</description>
      <pubDate>Mon, 01 Apr 2026 10:00:00 GMT</pubDate>
      <author>researcher@example.com</author>
    </item>
    <item>
      <title>Quantum Computing Update</title>
      <link>https://example.com/quantum</link>
      <description>Latest advances in quantum error correction.</description>
      <pubDate>Sun, 31 Mar 2026 08:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>
"""


# ---------- RSS scanning ----------


@pytest.mark.asyncio
async def test_scan_rss_feed():
    """SourceScanner should parse an RSS feed and return DiscoveredItem objects."""
    mock_response = MagicMock()
    mock_response.text = SAMPLE_RSS_XML
    mock_response.raise_for_status = MagicMock()

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)

    with patch("app.services.research.monitor.httpx.AsyncClient", return_value=mock_client):
        scanner = SourceScanner()
        items = await scanner.scan_source(
            source_type=SourceType.RSS,
            url="https://example.com/feed.xml",
            name="Test Feed",
        )

    assert len(items) == 2
    assert items[0].title == "New AI Model Released"
    assert items[0].url == "https://example.com/ai-model"
    assert items[0].source_type == SourceType.RSS
    assert items[0].content_hash != ""  # hash should have been computed
    assert items[1].title == "Quantum Computing Update"


# ---------- Duplicate detection ----------


@pytest.mark.asyncio
async def test_duplicate_detector_same_hash():
    """Items with the same content hash should be detected as duplicates."""
    dedup = DuplicateDetector()

    item1 = DiscoveredItem(
        title="Test Article",
        url="https://example.com/a",
        source_name="Feed A",
        source_type=SourceType.RSS,
    )
    item1.compute_hash()

    item2 = DiscoveredItem(
        title="Test Article",
        url="https://example.com/a",
        source_name="Feed B",
        source_type=SourceType.RSS,
    )
    item2.compute_hash()

    assert dedup.is_duplicate(item1) is False
    assert dedup.is_duplicate(item2) is True


@pytest.mark.asyncio
async def test_duplicate_detector_similar_titles():
    """Items with very similar titles should be detected as duplicates."""
    dedup = DuplicateDetector()

    item1 = DiscoveredItem(
        title="New Breakthrough in Large Language Model Training Efficiency",
        url="https://example.com/article1",
        source_name="Source A",
        source_type=SourceType.RSS,
    )
    item1.compute_hash()
    dedup.is_duplicate(item1)  # register it

    item2 = DiscoveredItem(
        title="New Breakthrough in Large Language Model Training Efficiency Methods",
        url="https://example.com/article2",
        source_name="Source B",
        source_type=SourceType.RSS,
    )
    item2.content_hash = "different-hash"  # different hash, but similar title

    assert dedup.is_duplicate(item2) is True


@pytest.mark.asyncio
async def test_duplicate_detector_different_items():
    """Clearly different items should not be marked as duplicates."""
    dedup = DuplicateDetector()

    item1 = DiscoveredItem(
        title="Quantum Computing Breakthrough",
        url="https://example.com/quantum",
        source_name="Source A",
        source_type=SourceType.RSS,
    )
    item1.compute_hash()
    dedup.is_duplicate(item1)

    item2 = DiscoveredItem(
        title="New Cybersecurity Framework Released",
        url="https://example.com/cyber",
        source_name="Source B",
        source_type=SourceType.RSS,
    )
    item2.compute_hash()

    assert dedup.is_duplicate(item2) is False


# ---------- Orchestrator dedup ----------


@pytest.mark.asyncio
async def test_research_orchestrator_deduplicates():
    """The orchestrator should filter out duplicate items across sources."""
    scanner = SourceScanner()

    # Create two identical items from different sources
    item_a = DiscoveredItem(
        title="Same Article",
        url="https://example.com/same",
        source_name="Source A",
        source_type=SourceType.RSS,
    )
    item_a.compute_hash()

    item_b = DiscoveredItem(
        title="Same Article",
        url="https://example.com/same",
        source_name="Source B",
        source_type=SourceType.RSS,
    )
    item_b.compute_hash()

    scanner.scan_source = AsyncMock(side_effect=[[item_a], [item_b]])

    dedup = DuplicateDetector()
    orchestrator = ResearchOrchestrator(scanner=scanner, dedup=dedup)

    sources = [
        {"name": "A", "type": "rss", "url": "https://a.com/feed"},
        {"name": "B", "type": "rss", "url": "https://b.com/feed"},
    ]
    results = await orchestrator.run_scan_cycle(sources)

    # Only one should survive dedup
    assert len(results) == 1


# ---------- Watchlist keyword filtering ----------


@pytest.mark.asyncio
async def test_watchlist_keyword_filtering():
    """Items should be filtered to only those matching watchlist keywords."""
    scanner = SourceScanner()

    items = [
        DiscoveredItem(
            title="Quantum Computing Advance",
            url="https://example.com/quantum",
            source_name="Feed",
            source_type=SourceType.RSS,
            summary="Major progress in quantum error correction.",
        ),
        DiscoveredItem(
            title="New JavaScript Framework",
            url="https://example.com/js",
            source_name="Feed",
            source_type=SourceType.RSS,
            summary="Yet another JS framework released.",
        ),
        DiscoveredItem(
            title="AI Robotics Integration",
            url="https://example.com/robots",
            source_name="Feed",
            source_type=SourceType.RSS,
            summary="Robots now use quantum-inspired algorithms.",
        ),
    ]
    for item in items:
        item.compute_hash()

    scanner.scan_source = AsyncMock(return_value=items)

    dedup = DuplicateDetector()
    orchestrator = ResearchOrchestrator(scanner=scanner, dedup=dedup)

    sources = [{"name": "Feed", "type": "rss", "url": "https://example.com/feed"}]
    results = await orchestrator.run_scan_cycle(sources, watchlist_keywords=["quantum"])

    # Only items with "quantum" in title or summary
    assert len(results) == 2
    titles = {r.title for r in results}
    assert "Quantum Computing Advance" in titles
    assert "AI Robotics Integration" in titles
    assert "New JavaScript Framework" not in titles
