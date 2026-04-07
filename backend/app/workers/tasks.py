"""
Background Worker Tasks.
These are the async tasks that run in the ARQ worker process.
They handle the heavy lifting: ingestion, analysis, generation, research scans.
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from arq import ArqRedis

logger = logging.getLogger(__name__)


async def process_ingestion(
    ctx: dict[str, Any],
    job_id: str,
    tenant_id: str,
    file_path: str | None = None,
    url: str | None = None,
    output_types: list[str] | None = None,
    tone: str = "professional_corporate",
    brand_profile_id: str | None = None,
) -> dict[str, Any]:
    """
    Main ingestion pipeline task.
    1. Extract content from file/URL
    2. Run analysis pipeline
    3. Generate requested outputs
    4. Send alerts if breakthrough detected
    """
    from ..services.ingestion.extractor import ContentExtractor, detect_content_type, ContentType
    from ..services.analysis.analyzer import AnalysisPipeline
    from ..services.generation.content_generator import (
        ContentGenerator, OutputType, TonePreset, BrandContext,
    )
    from ..services.llm_provider import LLMService, LLMProvider
    from ..core.config import get_settings

    settings = get_settings()
    llm = LLMService(
        primary_provider=LLMProvider(settings.DEFAULT_LLM_PROVIDER),
        anthropic_api_key=settings.ANTHROPIC_API_KEY,
        openai_api_key=settings.OPENAI_API_KEY,
        gemini_api_key=settings.GEMINI_API_KEY,
    )

    extractor = ContentExtractor()
    analyzer = AnalysisPipeline(llm)
    generator = ContentGenerator(llm)

    result: dict[str, Any] = {"job_id": job_id, "status": "processing"}

    try:
        # Step 1: Extract content
        logger.info(f"[{job_id}] Starting extraction")
        if file_path:
            content_type = detect_content_type(file_path)
            extracted = await extractor.extract_from_file(file_path, content_type)
        elif url:
            extracted = await extractor.extract_from_url(url)
        else:
            raise ValueError("Either file_path or url must be provided")

        result["extraction"] = {
            "title": extracted.title,
            "word_count": extracted.word_count,
            "content_type": extracted.content_type.value,
        }

        # Step 2: Run analysis
        logger.info(f"[{job_id}] Starting analysis")
        analysis = await analyzer.analyze(
            content=extracted.text,
            title=extracted.title,
            content_type=extracted.content_type.value,
            images=extracted.images if extracted.images else None,
        )

        result["analysis"] = {
            "overall_score": analysis.scores.overall,
            "novelty_score": analysis.scores.novelty,
            "is_breakthrough": analysis.is_breakthrough,
            "category": analysis.category,
            "tags": analysis.tags,
            "short_summary": analysis.short_summary,
        }

        # Step 3: Generate requested outputs
        if output_types:
            logger.info(f"[{job_id}] Generating outputs: {output_types}")
            brand = BrandContext()  # Load from DB by brand_profile_id in production
            tone_preset = TonePreset(tone)

            requested = [OutputType(ot) for ot in output_types]
            outputs = await generator.generate_multiple(
                analysis=analysis,
                output_types=requested,
                tone=tone_preset,
                brand=brand,
            )

            result["outputs"] = [
                {
                    "type": out.output_type.value,
                    "title": out.title,
                    "content_preview": out.content[:200],
                    "tokens_used": out.tokens_used,
                }
                for out in outputs
            ]

        result["status"] = "completed"
        logger.info(f"[{job_id}] Pipeline completed successfully")

    except Exception as e:
        logger.error(f"[{job_id}] Pipeline failed: {e}", exc_info=True)
        result["status"] = "failed"
        result["error"] = str(e)

    return result


async def run_research_scan(
    ctx: dict[str, Any],
    tenant_id: str,
    source_configs: list[dict[str, Any]] | None = None,
    watchlist_keywords: list[str] | None = None,
) -> dict[str, Any]:
    """
    Run a research scan cycle.
    Scans all configured sources, deduplicates, and queues analysis for high-signal items.
    """
    from ..services.research.monitor import SourceScanner, DuplicateDetector, ResearchOrchestrator, DEFAULT_SOURCES

    scanner = SourceScanner()
    dedup = DuplicateDetector()
    orchestrator = ResearchOrchestrator(scanner, dedup)

    sources = source_configs or DEFAULT_SOURCES
    items = await orchestrator.run_scan_cycle(sources, watchlist_keywords)

    result = {
        "tenant_id": tenant_id,
        "items_found": len(items),
        "items": [
            {
                "title": item.title,
                "url": item.url,
                "source": item.source_name,
                "published_at": item.published_at.isoformat() if item.published_at else None,
            }
            for item in items[:50]  # Limit response size
        ],
    }

    # Queue analysis for each discovered item
    redis: ArqRedis = ctx.get("redis")
    if redis:
        for item in items[:20]:  # Analyze top 20 per cycle
            await redis.enqueue_job(
                "process_ingestion",
                job_id=str(uuid.uuid4()),
                tenant_id=tenant_id,
                url=item.url,
                output_types=None,  # Just analyze, don't generate outputs yet
            )

    logger.info(f"Research scan complete: {len(items)} items found, queued for analysis")
    return result


async def generate_digest(
    ctx: dict[str, Any],
    tenant_id: str,
    period: str = "daily",
    recipient_email: str | None = None,
) -> dict[str, Any]:
    """
    Generate a periodic digest email summarizing recent discoveries.
    """
    # In production, query DB for recent high-scoring items
    logger.info(f"Generating {period} digest for tenant {tenant_id}")
    return {
        "tenant_id": tenant_id,
        "period": period,
        "status": "generated",
        "items_included": 0,
    }


async def render_video(
    ctx: dict[str, Any],
    content_output_id: str,
    tenant_id: str,
) -> dict[str, Any]:
    """Render a video from a video package."""
    from ..services.video.pipeline import VideoPipeline, VideoMode, NarrationGender

    pipeline = VideoPipeline()
    # In production, load script from DB by content_output_id
    logger.info(f"Video render requested for content {content_output_id}")
    return {"status": "queued", "content_output_id": content_output_id}


# ARQ worker class settings
class WorkerSettings:
    """ARQ worker configuration."""
    functions = [
        process_ingestion,
        run_research_scan,
        generate_digest,
        render_video,
    ]
    max_jobs = 5
    job_timeout = 600  # 10 minutes max per job
    queue_name = "techpulse:queue"

    @staticmethod
    async def on_startup(ctx: dict[str, Any]) -> None:
        logger.info("Worker started")

    @staticmethod
    async def on_shutdown(ctx: dict[str, Any]) -> None:
        logger.info("Worker shutting down")
