"""
Content Generation Engine.
Transforms analysis results into polished, publish-ready content
across multiple formats: blog, LinkedIn, executive summary, newsletter, video script, research brief.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from ..llm_provider import LLMService, ModelTier
from ..analysis.analyzer import AnalysisResult

logger = logging.getLogger(__name__)


class OutputType(str, Enum):
    BLOG = "blog"
    LINKEDIN = "linkedin"
    EXECUTIVE_SUMMARY = "executive_summary"
    NEWSLETTER = "newsletter"
    VIDEO_PACKAGE = "video_package"
    RESEARCH_BRIEF = "research_brief"
    SOCIAL_SHORT = "social_short"


class TonePreset(str, Enum):
    PROFESSIONAL_CORPORATE = "professional_corporate"
    TECHNICAL_EXPERT = "technical_expert"
    CONSULTANT_BRIEFING = "consultant_briefing"
    YOUTUBE_ENGAGING = "youtube_engaging"
    LINKEDIN_PROFESSIONAL = "linkedin_professional"
    INVESTOR_INSIGHT = "investor_insight"


TONE_INSTRUCTIONS: dict[TonePreset, str] = {
    TonePreset.PROFESSIONAL_CORPORATE: "Write in a professional corporate tone. Clear, authoritative, and polished. Suitable for Fortune 500 communication.",
    TonePreset.TECHNICAL_EXPERT: "Write as a deep technical expert. Use precise terminology, include technical details, and assume the reader has strong technical background.",
    TonePreset.CONSULTANT_BRIEFING: "Write as a senior management consultant briefing a C-suite executive. Focus on strategic implications, ROI, and actionable recommendations. Be concise and impactful.",
    TonePreset.YOUTUBE_ENGAGING: "Write in an engaging, conversational YouTube style. Use hooks, transitions, and storytelling. Make complex topics accessible and interesting. Include moments for visual emphasis.",
    TonePreset.LINKEDIN_PROFESSIONAL: "Write for LinkedIn. Professional but personable. Use short paragraphs, line breaks for readability. Include a hook opening and a call to action. No hashtag spam — use 3-5 relevant hashtags at the end.",
    TonePreset.INVESTOR_INSIGHT: "Write from an investor/analyst perspective. Focus on market opportunity, competitive dynamics, TAM, and investment thesis. Be data-driven and forward-looking.",
}


@dataclass
class BrandContext:
    """Brand-specific generation context."""
    company_name: str = "Fortress NetGuard"
    tagline: str = ""
    voice_style: str = ""
    custom_instructions: str = ""
    author_name: str = ""
    narration_gender: str = "male"


@dataclass
class GeneratedContent:
    """Output from content generation."""
    output_type: OutputType
    title: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    model_used: str = ""
    tokens_used: int = 0


# --- Prompt Templates ---

BLOG_PROMPT = """Write a professional blog article based on the following intelligence analysis.

SOURCE CONTENT SUMMARY:
{summary}

TECHNICAL ANALYSIS:
{technical_analysis}

BUSINESS ANALYSIS:
{business_analysis}

INSTRUCTIONS:
- Write a complete blog article of 800-1500 words
- Include an attention-grabbing headline
- Start with a compelling introduction that hooks the reader
- Structure with clear H2 and H3 sections
- Include technical depth but keep it accessible
- Add a "Why This Matters" section
- Add a "Business Implications" section
- End with a forward-looking conclusion
- Include a "Key Takeaways" bullet list
- {tone_instruction}
- {brand_instruction}

Format the output as:
# [Headline]

[Article body in markdown]

## Key Takeaways
- [bullet points]"""


LINKEDIN_PROMPT = """Write a LinkedIn post based on the following technology breakthrough analysis.

SUMMARY:
{summary}

KEY INSIGHT:
{business_analysis}

INSTRUCTIONS:
- Write a LinkedIn post of 150-300 words
- Start with a strong hook line that stops the scroll
- Use short paragraphs (1-3 sentences each)
- Include specific data points or facts when available
- Add a thought-provoking question or call to action
- {tone_instruction}
- {brand_instruction}
- End with 3-5 relevant hashtags
- Do NOT use emojis excessively (max 2-3 if any)
- Sound like a real human expert, not an AI

Format: Just the post text, ready to paste into LinkedIn."""


EXECUTIVE_SUMMARY_PROMPT = """Write an executive summary of this technology development.

CONTENT:
{summary}

TECHNICAL DETAILS:
{technical_analysis}

BUSINESS IMPACT:
{business_analysis}

INSTRUCTIONS:
- Write a 1-page executive summary (300-500 words)
- Lead with the bottom line — what does the executive need to know?
- Include: What happened, Why it matters, What to do about it
- Add a risk/opportunity assessment
- Include recommended actions (numbered list)
- {tone_instruction}
- {brand_instruction}

Format:
## Executive Summary: [Title]

**Bottom Line:** [One sentence]

[Body]

### Recommended Actions
1. [action]
2. [action]
3. [action]

### Risk Assessment
[brief risk/opportunity matrix]"""


NEWSLETTER_PROMPT = """Write an email newsletter section about this technology breakthrough.

SUMMARY:
{summary}

BUSINESS ANGLE:
{business_analysis}

INSTRUCTIONS:
- Write a newsletter segment of 200-400 words
- Start with a compelling subject line suggestion
- Write in an informative but engaging email style
- Include "What happened", "Why you should care", and "What's next"
- {tone_instruction}
- {brand_instruction}
- End with a CTA (read more, share, etc.)

Format:
**Subject Line:** [suggestion]

[Newsletter body in clean HTML-friendly markdown]"""


VIDEO_SCRIPT_PROMPT = """Write a YouTube video script based on this technology breakthrough analysis.

SUMMARY:
{summary}

TECHNICAL ANALYSIS:
{technical_analysis}

BUSINESS ANALYSIS:
{business_analysis}

INSTRUCTIONS:
- Write a complete narration script for a 5-8 minute YouTube video
- Structure:
  1. HOOK (0:00-0:30): Grab attention immediately with the most compelling fact
  2. INTRO (0:30-1:00): Brief context and what we'll cover
  3. THE BREAKTHROUGH (1:00-3:00): What happened and why it's significant
  4. TECHNICAL DEEP DIVE (3:00-5:00): How it works, explained clearly
  5. BUSINESS IMPACT (5:00-6:30): Who this affects and what it means
  6. WHAT'S NEXT (6:30-7:30): Future implications and predictions
  7. OUTRO (7:30-8:00): Summary, CTA, subscribe prompt
- Write natural spoken language (not essay-style)
- Include [VISUAL CUE] markers for what should appear on screen
- Include [B-ROLL] suggestions
- {tone_instruction}
- Narration style: {narration_style}
- {brand_instruction}

Also provide:
- 3 title options (SEO-optimized, engaging)
- SEO description (150 words)
- 10 tags
- 3 thumbnail text ideas
- Scene-by-scene storyboard (brief description of visuals per scene)

Format the response with clear section headers."""


RESEARCH_BRIEF_PROMPT = """Write a professional research brief on this technology development.

SUMMARY:
{summary}

TECHNICAL ANALYSIS:
{technical_analysis}

BUSINESS ANALYSIS:
{business_analysis}

INSTRUCTIONS:
- Write a 2-3 page research brief (600-1000 words)
- Include: Abstract, Background, Key Findings, Analysis, Implications, Recommendations
- Use formal research report style
- Include citations to source material where applicable
- {tone_instruction}
- {brand_instruction}
- Add a "Methodology Note" at the end explaining the AI-assisted analysis

Format as a professional report with clear sections."""


class ContentGenerator:
    """
    Generates publish-ready content from analysis results.
    Supports multiple output types and tone presets.
    """

    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    async def generate(
        self,
        analysis: AnalysisResult,
        output_type: OutputType,
        tone: TonePreset = TonePreset.PROFESSIONAL_CORPORATE,
        brand: BrandContext | None = None,
    ) -> GeneratedContent:
        """Generate a single content output from analysis results."""
        brand = brand or BrandContext()
        generators = {
            OutputType.BLOG: self._generate_blog,
            OutputType.LINKEDIN: self._generate_linkedin,
            OutputType.EXECUTIVE_SUMMARY: self._generate_executive_summary,
            OutputType.NEWSLETTER: self._generate_newsletter,
            OutputType.VIDEO_PACKAGE: self._generate_video_package,
            OutputType.RESEARCH_BRIEF: self._generate_research_brief,
        }

        generator = generators.get(output_type)
        if not generator:
            raise ValueError(f"Unsupported output type: {output_type}")

        return await generator(analysis, tone, brand)

    async def generate_multiple(
        self,
        analysis: AnalysisResult,
        output_types: list[OutputType],
        tone: TonePreset = TonePreset.PROFESSIONAL_CORPORATE,
        brand: BrandContext | None = None,
    ) -> list[GeneratedContent]:
        """Generate multiple content outputs. Could be parallelized in production."""
        import asyncio
        tasks = [
            self.generate(analysis, ot, tone, brand)
            for ot in output_types
        ]
        return await asyncio.gather(*tasks)

    def _build_tone_instruction(self, tone: TonePreset) -> str:
        return TONE_INSTRUCTIONS.get(tone, TONE_INSTRUCTIONS[TonePreset.PROFESSIONAL_CORPORATE])

    def _build_brand_instruction(self, brand: BrandContext) -> str:
        parts = []
        if brand.company_name:
            parts.append(f"This content is published by {brand.company_name}.")
        if brand.voice_style:
            parts.append(f"Voice style: {brand.voice_style}")
        if brand.custom_instructions:
            parts.append(brand.custom_instructions)
        if brand.author_name:
            parts.append(f"Author attribution: {brand.author_name}")
        return " ".join(parts) if parts else "No specific brand instructions."

    async def _generate_blog(
        self, analysis: AnalysisResult, tone: TonePreset, brand: BrandContext
    ) -> GeneratedContent:
        prompt = BLOG_PROMPT.format(
            summary=analysis.short_summary,
            technical_analysis=analysis.technical_analysis[:3000],
            business_analysis=analysis.business_analysis[:3000],
            tone_instruction=self._build_tone_instruction(tone),
            brand_instruction=self._build_brand_instruction(brand),
        )

        response = await self.llm.generate(
            prompt=prompt,
            model_tier=ModelTier.STANDARD,
            temperature=0.7,
            max_tokens=4000,
        )

        # Extract title from first heading
        lines = response.content.strip().split("\n")
        title = lines[0].lstrip("# ").strip() if lines else "Technology Breakthrough Analysis"

        return GeneratedContent(
            output_type=OutputType.BLOG,
            title=title,
            content=response.content,
            model_used=response.model,
            tokens_used=response.total_tokens,
        )

    async def _generate_linkedin(
        self, analysis: AnalysisResult, tone: TonePreset, brand: BrandContext
    ) -> GeneratedContent:
        prompt = LINKEDIN_PROMPT.format(
            summary=analysis.short_summary,
            business_analysis=analysis.business_analysis[:2000],
            tone_instruction=self._build_tone_instruction(TonePreset.LINKEDIN_PROFESSIONAL),
            brand_instruction=self._build_brand_instruction(brand),
        )

        response = await self.llm.generate(
            prompt=prompt,
            model_tier=ModelTier.STANDARD,
            temperature=0.7,
            max_tokens=1000,
        )

        return GeneratedContent(
            output_type=OutputType.LINKEDIN,
            title="LinkedIn Post",
            content=response.content,
            model_used=response.model,
            tokens_used=response.total_tokens,
        )

    async def _generate_executive_summary(
        self, analysis: AnalysisResult, tone: TonePreset, brand: BrandContext
    ) -> GeneratedContent:
        prompt = EXECUTIVE_SUMMARY_PROMPT.format(
            summary=analysis.short_summary,
            technical_analysis=analysis.technical_analysis[:2000],
            business_analysis=analysis.business_analysis[:2000],
            tone_instruction=self._build_tone_instruction(TonePreset.CONSULTANT_BRIEFING),
            brand_instruction=self._build_brand_instruction(brand),
        )

        response = await self.llm.generate(
            prompt=prompt,
            model_tier=ModelTier.STANDARD,
            temperature=0.5,
            max_tokens=2000,
        )

        return GeneratedContent(
            output_type=OutputType.EXECUTIVE_SUMMARY,
            title="Executive Summary",
            content=response.content,
            model_used=response.model,
            tokens_used=response.total_tokens,
        )

    async def _generate_newsletter(
        self, analysis: AnalysisResult, tone: TonePreset, brand: BrandContext
    ) -> GeneratedContent:
        prompt = NEWSLETTER_PROMPT.format(
            summary=analysis.short_summary,
            business_analysis=analysis.business_analysis[:2000],
            tone_instruction=self._build_tone_instruction(tone),
            brand_instruction=self._build_brand_instruction(brand),
        )

        response = await self.llm.generate(
            prompt=prompt,
            model_tier=ModelTier.FAST,  # Newsletter segments are shorter, FAST tier is fine
            temperature=0.7,
            max_tokens=1500,
        )

        return GeneratedContent(
            output_type=OutputType.NEWSLETTER,
            title="Newsletter Segment",
            content=response.content,
            model_used=response.model,
            tokens_used=response.total_tokens,
        )

    async def _generate_video_package(
        self, analysis: AnalysisResult, tone: TonePreset, brand: BrandContext
    ) -> GeneratedContent:
        narration_style = "confident male narrator" if brand.narration_gender == "male" else "confident female narrator"

        prompt = VIDEO_SCRIPT_PROMPT.format(
            summary=analysis.short_summary,
            technical_analysis=analysis.technical_analysis[:3000],
            business_analysis=analysis.business_analysis[:3000],
            tone_instruction=self._build_tone_instruction(TonePreset.YOUTUBE_ENGAGING),
            narration_style=narration_style,
            brand_instruction=self._build_brand_instruction(brand),
        )

        response = await self.llm.generate(
            prompt=prompt,
            model_tier=ModelTier.STANDARD,
            temperature=0.7,
            max_tokens=6000,
        )

        return GeneratedContent(
            output_type=OutputType.VIDEO_PACKAGE,
            title="Video Package",
            content=response.content,
            metadata={"narration_gender": brand.narration_gender},
            model_used=response.model,
            tokens_used=response.total_tokens,
        )

    async def _generate_research_brief(
        self, analysis: AnalysisResult, tone: TonePreset, brand: BrandContext
    ) -> GeneratedContent:
        prompt = RESEARCH_BRIEF_PROMPT.format(
            summary=analysis.short_summary,
            technical_analysis=analysis.technical_analysis[:3000],
            business_analysis=analysis.business_analysis[:3000],
            tone_instruction=self._build_tone_instruction(TonePreset.TECHNICAL_EXPERT),
            brand_instruction=self._build_brand_instruction(brand),
        )

        response = await self.llm.generate(
            prompt=prompt,
            model_tier=ModelTier.STANDARD,
            temperature=0.5,
            max_tokens=4000,
        )

        return GeneratedContent(
            output_type=OutputType.RESEARCH_BRIEF,
            title="Research Brief",
            content=response.content,
            model_used=response.model,
            tokens_used=response.total_tokens,
        )
