"""
Intelligence Analysis Pipeline.
Takes extracted content and produces structured analysis:
summaries, scores, classifications, and business insights.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from ..llm_provider import LLMService, LLMResponse, ModelTier

logger = logging.getLogger(__name__)


class AnalysisType(str, Enum):
    SUMMARY = "summary"
    TECHNICAL = "technical"
    BUSINESS = "business"
    STRATEGIC = "strategic"
    COMPARISON = "comparison"


@dataclass
class BreakthroughScore:
    """Composite score for a technology breakthrough."""
    novelty: float = 0.0           # 0-100: How new/original is this?
    technical_significance: float = 0.0  # 0-100: How technically important?
    commercial_impact: float = 0.0  # 0-100: How big is the market impact?
    strategic_relevance: float = 0.0  # 0-100: How relevant to enterprise strategy?
    hype_score: float = 0.0        # 0-100: How much is hype vs substance? (high = more hype)
    overall: float = 0.0          # Weighted composite

    def compute_overall(self) -> float:
        # Penalize hype — substance matters more
        substance_factor = max(0, 1 - (self.hype_score / 200))  # 50% hype = 0.75 factor
        raw = (
            self.novelty * 0.25
            + self.technical_significance * 0.30
            + self.commercial_impact * 0.25
            + self.strategic_relevance * 0.20
        )
        self.overall = round(raw * substance_factor, 1)
        return self.overall


@dataclass
class AnalysisResult:
    """Complete analysis output for an intelligence item."""
    short_summary: str = ""
    technical_analysis: str = ""
    business_analysis: str = ""
    strategic_recommendations: str = ""
    scores: BreakthroughScore = field(default_factory=BreakthroughScore)
    category: str = ""
    tags: list[str] = field(default_factory=list)
    is_breakthrough: bool = False
    region: str = "global"
    comparison_notes: str = ""
    product_opportunities: list[str] = field(default_factory=list)
    investment_signals: list[str] = field(default_factory=list)
    model_used: str = ""
    total_tokens: int = 0


ANALYSIS_SYSTEM_PROMPT = """You are TechPulse AI, an expert technology intelligence analyst working for a professional technology advisory firm. Your analysis must be:
- Accurate and evidence-based
- Free from hype — distinguish real breakthroughs from marketing
- Commercially aware — always consider business implications
- Actionable — provide specific recommendations, not vague observations
- Concise but thorough

When scoring, be calibrated:
- Score 90+ only for genuinely transformative breakthroughs (new GPT-4 class model, room-temperature superconductor, etc.)
- Score 70-89 for significant advances with clear commercial applications
- Score 50-69 for incremental but meaningful improvements
- Score below 50 for routine updates, minor improvements, or mostly hype

Always be honest about hype. If a development is being overhyped by media, say so."""


SCORING_PROMPT = """Analyze the following content and provide a structured assessment.

CONTENT:
{content}

Respond ONLY with valid JSON in this exact format:
{{
    "novelty_score": <0-100>,
    "technical_significance_score": <0-100>,
    "commercial_impact_score": <0-100>,
    "strategic_relevance_score": <0-100>,
    "hype_score": <0-100>,
    "category": "<one of: ai_ml, cybersecurity, robotics, drones, quantum_computing, enterprise_it, semiconductors, biotech, space_tech, energy_tech, blockchain, other>",
    "tags": ["tag1", "tag2", "tag3"],
    "is_breakthrough": <true/false>,
    "region": "<global/north_america/europe/asia/middle_east/other>",
    "one_line_summary": "<one sentence summary>",
    "why_it_matters": "<2-3 sentences on significance>",
    "hype_assessment": "<1-2 sentences on hype vs substance>"
}}"""


SUMMARY_PROMPT = """Provide a comprehensive summary of the following content.

CONTENT:
{content}

Generate TWO summaries:
1. SHORT SUMMARY (2-3 sentences): The essential takeaway for a busy executive.
2. DETAILED SUMMARY (3-5 paragraphs): A thorough but readable summary covering all key points, findings, and implications.

Format your response as:
## Short Summary
[your short summary]

## Detailed Summary
[your detailed summary]"""


TECHNICAL_ANALYSIS_PROMPT = """Provide a deep technical analysis of this technology development.

CONTENT:
{content}

Cover:
1. **Technical Innovation**: What is technically new or different?
2. **Architecture/Approach**: How does it work at a technical level?
3. **Comparison to Prior Art**: How does this compare to existing solutions?
4. **Limitations**: What are the technical limitations or caveats?
5. **Scalability**: Can this scale? What are the engineering challenges?
6. **Timeline to Production**: How far is this from real-world deployment?

Be precise. Avoid hype. Focus on substance."""


BUSINESS_ANALYSIS_PROMPT = """Analyze the business implications of this technology development.

CONTENT:
{content}

TECHNICAL CONTEXT:
{technical_analysis}

Cover:
1. **Market Impact**: Which markets and industries are affected?
2. **Revenue Opportunities**: What new products, services, or business models does this enable?
3. **Competitive Landscape**: Who benefits? Who is disrupted?
4. **Investment Signals**: Is this investable? What companies to watch?
5. **ROI Potential**: For enterprises adopting this, what's the potential ROI?
6. **Risk Factors**: What could prevent commercial success?
7. **Product Ideas**: Specific product or service ideas this enables.
8. **Strategic Recommendations**: What should enterprise buyers do?

Be specific and actionable. Provide concrete recommendations, not vague possibilities."""


class AnalysisPipeline:
    """
    Orchestrates the full analysis pipeline for an intelligence item.
    Uses the LLM provider abstraction for all AI-powered analysis.
    """

    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    async def analyze(
        self,
        content: str,
        title: str = "",
        content_type: str = "",
        images: list[dict] | None = None,
    ) -> AnalysisResult:
        """
        Run the full analysis pipeline on content.
        Uses FAST tier for scoring, STANDARD for summaries, STANDARD for deep analysis.
        """
        result = AnalysisResult()

        # Step 1: Score and classify (FAST model — cheap, quick)
        scores = await self._score_content(content)
        result.scores = scores["scores"]
        result.category = scores["category"]
        result.tags = scores["tags"]
        result.is_breakthrough = scores["is_breakthrough"]
        result.region = scores["region"]
        result.short_summary = scores.get("one_line_summary", "")

        # Step 2: Generate summaries (STANDARD model)
        summaries = await self._generate_summaries(content)
        result.short_summary = summaries.get("short", result.short_summary)
        result.technical_analysis = ""  # Will be filled in step 3

        # Step 3: Deep technical analysis (STANDARD model)
        tech = await self._technical_analysis(content)
        result.technical_analysis = tech

        # Step 4: Business analysis (STANDARD model, uses tech analysis as context)
        business = await self._business_analysis(content, tech)
        result.business_analysis = business["analysis"]
        result.strategic_recommendations = business["recommendations"]
        result.product_opportunities = business.get("product_ideas", [])
        result.investment_signals = business.get("investment_signals", [])

        # Step 5: If images present, analyze them for additional context
        if images:
            vision_context = await self._analyze_images(images)
            if vision_context:
                result.technical_analysis += f"\n\n## Visual Analysis\n{vision_context}"

        logger.info(
            f"Analysis complete: overall_score={result.scores.overall}, "
            f"breakthrough={result.is_breakthrough}, category={result.category}"
        )
        return result

    async def _score_content(self, content: str) -> dict[str, Any]:
        """Score content for novelty, significance, hype, etc."""
        # Truncate content to avoid excessive token usage
        truncated = content[:8000] if len(content) > 8000 else content

        response = await self.llm.generate(
            prompt=SCORING_PROMPT.format(content=truncated),
            system_prompt=ANALYSIS_SYSTEM_PROMPT,
            model_tier=ModelTier.FAST,  # Use cheap model for scoring
            temperature=0.3,  # Low temperature for consistent scoring
            json_mode=True,
        )

        try:
            data = json.loads(response.content)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse scoring response: {response.content[:200]}")
            data = {}

        scores = BreakthroughScore(
            novelty=float(data.get("novelty_score", 50)),
            technical_significance=float(data.get("technical_significance_score", 50)),
            commercial_impact=float(data.get("commercial_impact_score", 50)),
            strategic_relevance=float(data.get("strategic_relevance_score", 50)),
            hype_score=float(data.get("hype_score", 50)),
        )
        scores.compute_overall()

        return {
            "scores": scores,
            "category": data.get("category", "other"),
            "tags": data.get("tags", []),
            "is_breakthrough": data.get("is_breakthrough", False),
            "region": data.get("region", "global"),
            "one_line_summary": data.get("one_line_summary", ""),
        }

    async def _generate_summaries(self, content: str) -> dict[str, str]:
        """Generate short and detailed summaries."""
        truncated = content[:12000] if len(content) > 12000 else content

        response = await self.llm.generate(
            prompt=SUMMARY_PROMPT.format(content=truncated),
            system_prompt=ANALYSIS_SYSTEM_PROMPT,
            model_tier=ModelTier.STANDARD,
            temperature=0.5,
        )

        text = response.content
        short = ""
        detailed = ""

        if "## Short Summary" in text and "## Detailed Summary" in text:
            parts = text.split("## Detailed Summary")
            short = parts[0].replace("## Short Summary", "").strip()
            detailed = parts[1].strip() if len(parts) > 1 else ""
        else:
            short = text[:500]
            detailed = text

        return {"short": short, "detailed": detailed}

    async def _technical_analysis(self, content: str) -> str:
        """Generate deep technical analysis."""
        truncated = content[:12000] if len(content) > 12000 else content

        response = await self.llm.generate(
            prompt=TECHNICAL_ANALYSIS_PROMPT.format(content=truncated),
            system_prompt=ANALYSIS_SYSTEM_PROMPT,
            model_tier=ModelTier.STANDARD,
            temperature=0.4,
            max_tokens=3000,
        )
        return response.content

    async def _business_analysis(self, content: str, technical_analysis: str) -> dict[str, Any]:
        """Generate business impact analysis using technical analysis as context."""
        truncated = content[:8000] if len(content) > 8000 else content
        tech_truncated = technical_analysis[:4000] if len(technical_analysis) > 4000 else technical_analysis

        response = await self.llm.generate(
            prompt=BUSINESS_ANALYSIS_PROMPT.format(
                content=truncated,
                technical_analysis=tech_truncated,
            ),
            system_prompt=ANALYSIS_SYSTEM_PROMPT,
            model_tier=ModelTier.STANDARD,
            temperature=0.5,
            max_tokens=3000,
        )

        return {
            "analysis": response.content,
            "recommendations": "",  # Extracted from the analysis text
            "product_ideas": [],
            "investment_signals": [],
        }

    async def _analyze_images(self, images: list[dict]) -> str:
        """Analyze images using vision model for charts, diagrams, screenshots."""
        results = []
        for i, img in enumerate(images[:3]):  # Limit to 3 images
            if "data" not in img:
                continue
            try:
                response = await self.llm.analyze_image(
                    image_data=img["data"],
                    prompt="Describe this image in detail. If it's a chart, extract the data points. If it's a diagram, explain the architecture. If it's a screenshot, describe what it shows.",
                    media_type=img.get("media_type", "image/png"),
                    model_tier=ModelTier.FAST,
                )
                results.append(f"**Image {i+1}:** {response.content}")
            except Exception as e:
                logger.warning(f"Vision analysis failed for image {i}: {e}")

        return "\n\n".join(results) if results else ""
