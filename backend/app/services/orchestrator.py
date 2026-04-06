"""
Pipeline Orchestrator.
The central coordinator that ties together ingestion, analysis, generation,
alerting, and publishing into a unified pipeline. This is what makes
TechPulse AI work as an autonomous system.
"""
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from .llm_provider import LLMService, LLMProvider, ModelTier
from .ingestion.extractor import ContentExtractor, ExtractedContent, ContentType, detect_content_type
from .analysis.analyzer import AnalysisPipeline, AnalysisResult
from .generation.content_generator import (
    ContentGenerator, OutputType, TonePreset, BrandContext, GeneratedContent,
)
from .video.pipeline import VideoPipeline, VideoMode, NarrationGender
from .alerts.alert_service import AlertService, AlertPayload, AlertType, DeliveryChannel
from .publishing.publisher import PublishingService, PublishChannel

logger = logging.getLogger(__name__)


@dataclass
class PipelineConfig:
    """Configuration for a pipeline run."""
    tenant_id: str
    output_types: list[OutputType]
    tone: TonePreset = TonePreset.PROFESSIONAL_CORPORATE
    brand: BrandContext | None = None
    auto_alert: bool = True
    auto_publish: bool = False
    publish_channels: list[PublishChannel] | None = None
    alert_threshold: float = 60.0  # Minimum score to trigger alert
    video_mode: VideoMode = VideoMode.AI_NARRATOR
    narration_gender: NarrationGender = NarrationGender.MALE


@dataclass
class PipelineResult:
    """Complete result from a pipeline execution."""
    job_id: str
    status: str
    extracted: ExtractedContent | None = None
    analysis: AnalysisResult | None = None
    outputs: list[GeneratedContent] | None = None
    alerts_sent: bool = False
    published: bool = False
    error: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None

    @property
    def duration_seconds(self) -> float:
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return 0.0


class PipelineOrchestrator:
    """
    Orchestrates the full TechPulse AI pipeline.
    This is the main entry point for both user-initiated and autonomous processing.
    """

    def __init__(
        self,
        llm_service: LLMService,
        alert_service: AlertService | None = None,
        publishing_service: PublishingService | None = None,
    ):
        self.extractor = ContentExtractor()
        self.analyzer = AnalysisPipeline(llm_service)
        self.generator = ContentGenerator(llm_service)
        self.video_pipeline = VideoPipeline()
        self.alert_service = alert_service or AlertService()
        self.publisher = publishing_service or PublishingService()

    async def process_file(
        self,
        file_path: str,
        config: PipelineConfig,
    ) -> PipelineResult:
        """Process an uploaded file through the full pipeline."""
        content_type = detect_content_type(file_path)
        extracted = await self.extractor.extract_from_file(file_path, content_type)
        return await self._run_pipeline(extracted, config)

    async def process_url(
        self,
        url: str,
        config: PipelineConfig,
    ) -> PipelineResult:
        """Process a URL through the full pipeline."""
        extracted = await self.extractor.extract_from_url(url)
        return await self._run_pipeline(extracted, config)

    async def _run_pipeline(
        self,
        extracted: ExtractedContent,
        config: PipelineConfig,
    ) -> PipelineResult:
        """Execute the core pipeline: extract → analyze → generate → alert → publish."""
        job_id = str(uuid.uuid4())
        result = PipelineResult(
            job_id=job_id,
            status="processing",
            started_at=datetime.now(timezone.utc),
        )

        try:
            result.extracted = extracted
            logger.info(f"[{job_id}] Extracted: {extracted.word_count} words, type={extracted.content_type}")

            # --- Analysis ---
            analysis = await self.analyzer.analyze(
                content=extracted.text,
                title=extracted.title,
                content_type=extracted.content_type.value,
                images=extracted.images or None,
            )
            result.analysis = analysis
            logger.info(
                f"[{job_id}] Analyzed: score={analysis.scores.overall}, "
                f"breakthrough={analysis.is_breakthrough}, category={analysis.category}"
            )

            # --- Content Generation ---
            if config.output_types:
                brand = config.brand or BrandContext()
                outputs = await self.generator.generate_multiple(
                    analysis=analysis,
                    output_types=config.output_types,
                    tone=config.tone,
                    brand=brand,
                )
                result.outputs = outputs
                logger.info(f"[{job_id}] Generated {len(outputs)} outputs")

                # --- Video Package Enhancement ---
                if OutputType.VIDEO_PACKAGE in config.output_types:
                    video_output = next(
                        (o for o in outputs if o.output_type == OutputType.VIDEO_PACKAGE), None
                    )
                    if video_output:
                        package = await self.video_pipeline.generate_package(
                            script_content=video_output.content,
                            mode=config.video_mode,
                            gender=config.narration_gender,
                        )
                        video_output.metadata["video_package"] = self.video_pipeline.export_storyboard(package)

            # --- Alerting ---
            if config.auto_alert and analysis.scores.overall >= config.alert_threshold:
                severity = self.alert_service.compute_severity(
                    analysis.scores.overall, analysis.is_breakthrough
                )
                await self.alert_service.send_alert(AlertPayload(
                    alert_type=AlertType.BREAKTHROUGH,
                    severity=severity,
                    title=f"[{analysis.category}] {extracted.title or 'New Discovery'}",
                    message=analysis.short_summary,
                    tenant_id=config.tenant_id,
                    channels=[DeliveryChannel.IN_APP, DeliveryChannel.EMAIL],
                ))
                result.alerts_sent = True

            # --- Publishing ---
            if config.auto_publish and config.publish_channels and result.outputs:
                for output in result.outputs:
                    await self.publisher.publish_multi(
                        channels=config.publish_channels,
                        title=output.title,
                        content=output.content,
                    )
                result.published = True

            result.status = "completed"

        except Exception as e:
            logger.error(f"[{job_id}] Pipeline failed: {e}", exc_info=True)
            result.status = "failed"
            result.error = str(e)

        result.completed_at = datetime.now(timezone.utc)
        logger.info(f"[{job_id}] Pipeline {result.status} in {result.duration_seconds:.1f}s")
        return result
