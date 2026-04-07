"""
Direct processing endpoint — synchronous analysis pipeline.
This bypasses the job queue and runs the full pipeline inline,
returning real LLM-generated content immediately.

Use this when you want instant results without infrastructure (Redis, workers).
"""
from __future__ import annotations

import logging
import re
import uuid
from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/process", tags=["Direct Processing"])

settings = get_settings()


class ProcessURLRequest(BaseModel):
    url: str
    output_types: list[str] = Field(default=["blog", "linkedin", "executive_summary"])
    tone: str = "professional_corporate"


class ProcessFileRequest(BaseModel):
    content: str  # Raw text content
    title: str = ""
    output_types: list[str] = Field(default=["blog", "linkedin", "executive_summary"])
    tone: str = "professional_corporate"


class ProcessResponse(BaseModel):
    title: str
    source_url: str = ""
    content_type: str
    word_count: int
    analysis: dict[str, Any]
    outputs: list[dict[str, Any]]


# --- YouTube Helpers ---

def extract_youtube_id(url: str) -> str | None:
    """Extract video ID from various YouTube URL formats."""
    patterns = [
        r'(?:v=|/v/|youtu\.be/)([a-zA-Z0-9_-]{11})',
        r'(?:embed/)([a-zA-Z0-9_-]{11})',
        r'(?:shorts/)([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


async def get_youtube_transcript(video_id: str) -> str:
    """Get YouTube video transcript using the transcript API."""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        ytt_api = YouTubeTranscriptApi()
        transcript = ytt_api.fetch(video_id)
        # Combine all text segments
        full_text = " ".join(
            snippet.text for snippet in transcript
        )
        return full_text
    except Exception as e:
        logger.warning(f"YouTube transcript API failed: {e}")
        return ""


async def get_youtube_metadata(video_id: str) -> dict[str, str]:
    """Fetch basic video metadata from YouTube page."""
    url = f"https://www.youtube.com/watch?v={video_id}"
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            resp = await client.get(url, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept-Language": "en-US,en;q=0.9",
            })
            html = resp.text

        title = ""
        description = ""

        # Extract title
        title_match = re.search(r'<meta name="title" content="([^"]*)"', html)
        if title_match:
            title = title_match.group(1)
        else:
            title_match = re.search(r'"title":"([^"]*)"', html)
            if title_match:
                title = title_match.group(1)

        # Extract description
        desc_match = re.search(r'<meta name="description" content="([^"]*)"', html)
        if desc_match:
            description = desc_match.group(1)

        # Extract channel name
        channel = ""
        channel_match = re.search(r'"ownerChannelName":"([^"]*)"', html)
        if channel_match:
            channel = channel_match.group(1)

        return {
            "title": title,
            "description": description,
            "channel": channel,
            "url": url,
        }
    except Exception as e:
        logger.warning(f"Failed to fetch YouTube metadata: {e}")
        return {"title": "", "description": "", "channel": "", "url": url}


async def extract_url_content(url: str) -> dict[str, Any]:
    """Extract content from a URL — handles YouTube and regular web pages."""
    # Check if YouTube
    video_id = extract_youtube_id(url)
    if video_id:
        metadata = await get_youtube_metadata(video_id)
        transcript = await get_youtube_transcript(video_id)

        if not transcript:
            # Fallback: use metadata description
            transcript = metadata.get("description", "")
            if not transcript:
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract transcript from this YouTube video. It may not have captions enabled."
                )

        return {
            "title": metadata.get("title", f"YouTube Video {video_id}"),
            "content": transcript,
            "content_type": "youtube_video",
            "source_url": url,
            "metadata": metadata,
            "word_count": len(transcript.split()),
        }

    # Regular URL — extract article content
    try:
        from app.services.ingestion.extractor import ContentExtractor
        extractor = ContentExtractor()
        extracted = await extractor.extract_from_url(url)
        return {
            "title": extracted.title,
            "content": extracted.text,
            "content_type": "article",
            "source_url": url,
            "metadata": extracted.metadata,
            "word_count": extracted.word_count,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to extract content from URL: {e}")


# --- LLM Analysis ---

async def run_llm_analysis(content: str, title: str, content_type: str) -> dict[str, Any]:
    """Run the analysis pipeline using the configured LLM."""
    from app.services.llm_provider import LLMService, LLMProvider, ModelTier

    if not settings.ANTHROPIC_API_KEY and not settings.OPENAI_API_KEY and not settings.GEMINI_API_KEY and not settings.GROQ_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="No LLM API key configured. Set GROQ_API_KEY, GEMINI_API_KEY, ANTHROPIC_API_KEY, or OPENAI_API_KEY in .env"
        )

    llm = LLMService(
        primary_provider=LLMProvider(settings.DEFAULT_LLM_PROVIDER),
        anthropic_api_key=settings.ANTHROPIC_API_KEY,
        openai_api_key=settings.OPENAI_API_KEY,
        gemini_api_key=settings.GEMINI_API_KEY,
        groq_api_key=settings.GROQ_API_KEY,
    )

    # Truncate content — Groq free tier has 6000 token/min limit
    # 1 token ≈ 0.75 words, so 2000 words ≈ 2700 tokens (leaves room for prompt + output)
    max_words = 2000
    words = content.split()
    if len(words) > max_words:
        analysis_content = " ".join(words[:max_words])
        logger.info(f"Truncated content from {len(words)} to {max_words} words for analysis")
    else:
        analysis_content = content

    # Helper to handle retries on rate limits
    async def _generate_with_retry(prompt: str, system: str, tier=ModelTier.FAST, temp=0.3, max_tok=2000, json_m=False, retries=2):
        import asyncio
        for attempt in range(retries + 1):
            try:
                return await llm.generate(
                    prompt=prompt, system_prompt=system, model_tier=tier,
                    temperature=temp, max_tokens=max_tok, json_mode=json_m,
                )
            except Exception as e:
                err_str = str(e)
                if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "rate" in err_str.lower():
                    if attempt < retries:
                        wait = 15 * (attempt + 1)
                        logger.warning(f"Rate limited, waiting {wait}s (attempt {attempt+1})")
                        await asyncio.sleep(wait)
                        continue
                    raise HTTPException(status_code=429, detail=f"LLM rate limit exceeded after {retries} retries. Please wait a minute and try again.")
                elif "401" in err_str or "API key" in err_str.lower():
                    raise HTTPException(status_code=401, detail=f"LLM API key is invalid or has no credits: {err_str[:200]}")
                raise HTTPException(status_code=500, detail=f"LLM generation failed: {err_str[:300]}")

    # Score and classify
    scoring_response = await _generate_with_retry(
        prompt=f"""Analyze this {content_type} content and provide a structured assessment.

TITLE: {title}

CONTENT:
{analysis_content}

Respond with valid JSON:
{{
    "novelty_score": <0-100>,
    "technical_significance_score": <0-100>,
    "commercial_impact_score": <0-100>,
    "hype_score": <0-100>,
    "category": "<ai_ml|cybersecurity|robotics|quantum_computing|enterprise_it|semiconductors|biotech|space_tech|energy_tech|other>",
    "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
    "is_breakthrough": <true|false>,
    "short_summary": "<2-3 sentence summary>",
    "key_points": ["point1", "point2", "point3", "point4", "point5"]
}}""",
        system="You are TechPulse AI, an expert technology analyst. Analyze the content thoroughly and provide accurate, calibrated scores. Be specific about what the content covers.",
        tier=ModelTier.FAST,
        temp=0.3,
        json_m=True,
    )

    import json
    try:
        analysis = json.loads(scoring_response.content)
    except json.JSONDecodeError:
        analysis = {
            "novelty_score": 50, "technical_significance_score": 50,
            "commercial_impact_score": 50, "hype_score": 30,
            "category": "other", "tags": [], "is_breakthrough": False,
            "short_summary": "Analysis parsing failed", "key_points": [],
        }

    analysis["model_used"] = scoring_response.model
    analysis["tokens_used"] = scoring_response.total_tokens
    return analysis


async def generate_output(
    llm_service: Any,
    content: str,
    title: str,
    analysis: dict,
    output_type: str,
    tone: str,
    content_type: str,
) -> dict[str, Any]:
    """Generate a single content output using the LLM."""
    from app.services.llm_provider import ModelTier

    tone_instructions = {
        "professional_corporate": "Write in a professional corporate tone. Clear, authoritative, polished.",
        "technical_expert": "Write as a deep technical expert with precise terminology.",
        "consultant_briefing": "Write as a senior consultant briefing a C-suite executive. Focus on strategic implications.",
        "youtube_engaging": "Write in an engaging, conversational style. Use hooks and storytelling.",
        "linkedin_professional": "Write for LinkedIn. Professional but personable. Short paragraphs.",
        "investor_insight": "Write from an investor perspective. Focus on market opportunity and ROI.",
    }

    tone_inst = tone_instructions.get(tone, tone_instructions["professional_corporate"])
    summary = analysis.get("short_summary", "")
    key_points = "\n".join(f"- {p}" for p in analysis.get("key_points", []))
    tags = ", ".join(analysis.get("tags", []))

    prompts = {
        "blog": f"""Write a professional blog article based on the following content analysis.

SOURCE: {title} ({content_type})
SUMMARY: {summary}
KEY POINTS:
{key_points}
TAGS: {tags}

FULL CONTENT:
{content[:2500]}

INSTRUCTIONS:
- Write a complete 800-1500 word blog article
- Use specific facts, data points, and insights from the actual content
- Include an engaging headline
- Structure with H2/H3 sections
- Add "Why This Matters" and "Business Implications" sections
- End with "Key Takeaways" bullet list
- {tone_inst}
- Reference specific details from the source material — do NOT be generic

Format as markdown starting with # Headline""",

        "linkedin": f"""Write a LinkedIn post based on this content.

SOURCE: {title} ({content_type})
SUMMARY: {summary}
KEY POINTS:
{key_points}

FULL CONTENT:
{content[:2000]}

INSTRUCTIONS:
- Write 150-300 words
- Start with a strong hook that stops the scroll
- Use specific facts from the source material
- Short paragraphs (1-3 sentences each)
- Include a thought-provoking question
- {tone_inst}
- End with 3-5 relevant hashtags
- Sound like a real human, not AI
- Reference SPECIFIC details from this content — not generic observations""",

        "executive_summary": f"""Write an executive summary of this content.

SOURCE: {title} ({content_type})
SUMMARY: {summary}
KEY POINTS:
{key_points}

FULL CONTENT:
{content[:2500]}

INSTRUCTIONS:
- Write a 300-500 word executive summary
- Lead with the bottom line
- Include: What happened, Why it matters, What to do about it
- Add numbered Recommended Actions
- Add Risk Assessment
- {tone_inst}
- Be SPECIFIC to this content — no generic templates""",

        "newsletter": f"""Write an email newsletter segment about this content.

SOURCE: {title} ({content_type})
SUMMARY: {summary}

FULL CONTENT:
{content[:2000]}

INSTRUCTIONS:
- Write 200-400 words
- Include a subject line suggestion
- Cover "What happened", "Why you should care", "What's next"
- {tone_inst}
- Be specific to the actual content""",

        "video_package": f"""Write a YouTube video script based on this content.

SOURCE: {title} ({content_type})
SUMMARY: {summary}
KEY POINTS:
{key_points}

FULL CONTENT:
{content[:2500]}

INSTRUCTIONS:
- Write a 5-8 minute narration script
- Structure: HOOK (0:00-0:30), CONTEXT (0:30-1:30), MAIN CONTENT (1:30-5:00), IMPLICATIONS (5:00-6:30), OUTRO (6:30-7:00)
- Include [VISUAL CUE] markers
- Write natural spoken language
- Provide 3 title options, SEO description, 10 tags, thumbnail ideas
- {tone_inst}
- Reference SPECIFIC details from the source""",

        "research_brief": f"""Write a professional research brief on this content.

SOURCE: {title} ({content_type})
SUMMARY: {summary}
KEY POINTS:
{key_points}

FULL CONTENT:
{content[:2500]}

INSTRUCTIONS:
- Write 600-1000 words
- Include: Abstract, Background, Key Findings, Analysis, Implications, Recommendations
- Use formal research style
- {tone_inst}
- Be SPECIFIC — reference actual data and findings from the content""",
    }

    prompt = prompts.get(output_type, prompts["blog"])

    response = await llm_service.generate(
        prompt=prompt,
        system_prompt="You are TechPulse AI, a professional technology intelligence analyst. Generate high-quality, specific content based on the source material provided. Never be generic — always reference specific details from the source.",
        model_tier=ModelTier.STANDARD,
        temperature=0.7,
        max_tokens=2000,
    )

    # Extract title from generated content
    gen_title = title
    lines = response.content.strip().split("\n")
    if lines and lines[0].startswith("#"):
        gen_title = lines[0].lstrip("# ").strip()

    return {
        "type": output_type,
        "title": gen_title,
        "content": response.content,
        "tokens_used": response.total_tokens,
        "model_used": response.model,
    }


# --- Main Endpoint ---

@router.post(
    "/url",
    response_model=ProcessResponse,
    summary="Process URL directly — real-time analysis and content generation",
)
async def process_url_direct(body: ProcessURLRequest):
    """
    Process a URL through the full pipeline synchronously.
    Extracts content, analyzes it with LLM, and generates requested outputs.
    Returns real, substantive content — not placeholders.

    Supports YouTube videos (via transcript API) and regular web articles.
    """
    logger.info(f"Direct processing: {body.url}")

    # Step 1: Extract content
    extracted = await extract_url_content(body.url)
    logger.info(f"Extracted: {extracted['word_count']} words, type={extracted['content_type']}")

    if extracted["word_count"] < 10:
        raise HTTPException(status_code=400, detail="Insufficient content extracted from URL")

    # Step 2: Analyze with LLM
    analysis = await run_llm_analysis(
        content=extracted["content"],
        title=extracted["title"],
        content_type=extracted["content_type"],
    )
    logger.info(f"Analysis complete: category={analysis.get('category')}")

    # Step 3: Generate outputs
    from app.services.llm_provider import LLMService, LLMProvider
    llm = LLMService(
        primary_provider=LLMProvider(settings.DEFAULT_LLM_PROVIDER),
        anthropic_api_key=settings.ANTHROPIC_API_KEY,
        openai_api_key=settings.OPENAI_API_KEY,
        gemini_api_key=settings.GEMINI_API_KEY,
        groq_api_key=settings.GROQ_API_KEY,
    )

    # Generate outputs sequentially to avoid rate limits on free tier
    import asyncio
    outputs = []
    for ot in body.output_types:
        output = await generate_output(
            llm_service=llm,
            content=extracted["content"],
            title=extracted["title"],
            analysis=analysis,
            output_type=ot,
            tone=body.tone,
            content_type=extracted["content_type"],
        )
        outputs.append(output)
        # Small delay between requests to stay under rate limits
        if len(body.output_types) > 1:
            await asyncio.sleep(2)
    logger.info(f"Generated {len(outputs)} outputs")

    return ProcessResponse(
        title=extracted["title"],
        source_url=body.url,
        content_type=extracted["content_type"],
        word_count=extracted["word_count"],
        analysis=analysis,
        outputs=list(outputs),
    )


@router.post(
    "/text",
    response_model=ProcessResponse,
    summary="Process raw text directly",
)
async def process_text_direct(body: ProcessFileRequest):
    """Process raw text content through the analysis + generation pipeline."""
    if len(body.content.split()) < 10:
        raise HTTPException(status_code=400, detail="Content too short for analysis")

    analysis = await run_llm_analysis(
        content=body.content,
        title=body.title or "Submitted Content",
        content_type="text",
    )

    from app.services.llm_provider import LLMService, LLMProvider
    llm = LLMService(
        primary_provider=LLMProvider(settings.DEFAULT_LLM_PROVIDER),
        anthropic_api_key=settings.ANTHROPIC_API_KEY,
        openai_api_key=settings.OPENAI_API_KEY,
        gemini_api_key=settings.GEMINI_API_KEY,
        groq_api_key=settings.GROQ_API_KEY,
    )

    import asyncio
    outputs = await asyncio.gather(*[
        generate_output(llm, body.content, body.title or "Content", analysis, ot, body.tone, "text")
        for ot in body.output_types
    ])

    return ProcessResponse(
        title=body.title or "Submitted Content",
        content_type="text",
        word_count=len(body.content.split()),
        analysis=analysis,
        outputs=list(outputs),
    )
