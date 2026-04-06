"""Tests for the content generation engine."""
from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from app.services.analysis.analyzer import AnalysisResult, BreakthroughScore
from app.services.generation.content_generator import (
    BrandContext,
    ContentGenerator,
    GeneratedContent,
    OutputType,
    TonePreset,
    TONE_INSTRUCTIONS,
)
from app.services.llm_provider import LLMResponse, LLMService


def _mock_llm() -> LLMService:
    """Return an LLMService with a mocked generate method."""
    service = LLMService.__new__(LLMService)
    service.primary_provider = "anthropic"
    service._clients = {}
    service.generate = AsyncMock()
    return service


def _sample_analysis() -> AnalysisResult:
    """Build a realistic AnalysisResult for content generation tests."""
    return AnalysisResult(
        short_summary="A major quantum computing breakthrough in error correction.",
        technical_analysis="The new technique uses topological codes to achieve 99.9% error rates.",
        business_analysis="This could accelerate the quantum computing market by 3-5 years.",
        strategic_recommendations="Enterprises should start pilot programs now.",
        scores=BreakthroughScore(
            novelty=85, technical_significance=90, commercial_impact=75,
            strategic_relevance=70, hype_score=20, overall=78.0,
        ),
        category="quantum_computing",
        tags=["quantum", "error-correction"],
        is_breakthrough=True,
    )


# ---------- Individual output types ----------


@pytest.mark.asyncio
async def test_generate_blog():
    llm = _mock_llm()
    llm.generate.return_value = LLMResponse(
        content="# Quantum Leap in Error Correction\n\nThe quantum computing world...",
        model="claude-sonnet-4-6-20260414",
        input_tokens=500,
        output_tokens=1000,
    )

    gen = ContentGenerator(llm)
    result = await gen.generate(_sample_analysis(), OutputType.BLOG)

    assert result.output_type == OutputType.BLOG
    assert result.title != ""
    assert len(result.content) > 0
    llm.generate.assert_called_once()


@pytest.mark.asyncio
async def test_generate_linkedin():
    llm = _mock_llm()
    llm.generate.return_value = LLMResponse(
        content="Just witnessed something extraordinary in quantum computing...\n\n#quantum #tech",
        model="test", input_tokens=100, output_tokens=200,
    )

    gen = ContentGenerator(llm)
    result = await gen.generate(_sample_analysis(), OutputType.LINKEDIN)

    assert result.output_type == OutputType.LINKEDIN
    assert result.title == "LinkedIn Post"


@pytest.mark.asyncio
async def test_generate_executive_summary():
    llm = _mock_llm()
    llm.generate.return_value = LLMResponse(
        content="## Executive Summary: Quantum Error Correction\n\n**Bottom Line:** Game changer.",
        model="test", input_tokens=100, output_tokens=200,
    )

    gen = ContentGenerator(llm)
    result = await gen.generate(_sample_analysis(), OutputType.EXECUTIVE_SUMMARY)

    assert result.output_type == OutputType.EXECUTIVE_SUMMARY
    assert result.title == "Executive Summary"


@pytest.mark.asyncio
async def test_generate_newsletter():
    llm = _mock_llm()
    llm.generate.return_value = LLMResponse(
        content="**Subject Line:** The Quantum Breakthrough You Cannot Ignore\n\nDear readers...",
        model="test", input_tokens=100, output_tokens=200,
    )

    gen = ContentGenerator(llm)
    result = await gen.generate(_sample_analysis(), OutputType.NEWSLETTER)

    assert result.output_type == OutputType.NEWSLETTER
    assert result.title == "Newsletter Segment"


@pytest.mark.asyncio
async def test_generate_video_package():
    llm = _mock_llm()
    llm.generate.return_value = LLMResponse(
        content="# HOOK\n[VISUAL CUE] Dramatic zoom on quantum chip...",
        model="test", input_tokens=500, output_tokens=2000,
    )

    gen = ContentGenerator(llm)
    brand = BrandContext(narration_gender="female")
    result = await gen.generate(_sample_analysis(), OutputType.VIDEO_PACKAGE, brand=brand)

    assert result.output_type == OutputType.VIDEO_PACKAGE
    assert result.metadata.get("narration_gender") == "female"


# ---------- Multiple outputs ----------


@pytest.mark.asyncio
async def test_generate_multiple_outputs():
    llm = _mock_llm()
    llm.generate.return_value = LLMResponse(
        content="# Generated Content\n\nBody text here.",
        model="test", input_tokens=100, output_tokens=200,
    )

    gen = ContentGenerator(llm)
    results = await gen.generate_multiple(
        _sample_analysis(),
        output_types=[OutputType.BLOG, OutputType.LINKEDIN, OutputType.NEWSLETTER],
    )

    assert len(results) == 3
    types = {r.output_type for r in results}
    assert OutputType.BLOG in types
    assert OutputType.LINKEDIN in types
    assert OutputType.NEWSLETTER in types


# ---------- Tone instructions ----------


@pytest.mark.asyncio
async def test_tone_instructions_applied():
    """Verify the tone instruction string is included in the prompt sent to the LLM."""
    llm = _mock_llm()
    llm.generate.return_value = LLMResponse(
        content="# Post\nContent.", model="test", input_tokens=0, output_tokens=0,
    )

    gen = ContentGenerator(llm)
    await gen.generate(
        _sample_analysis(),
        OutputType.BLOG,
        tone=TonePreset.TECHNICAL_EXPERT,
    )

    # The prompt passed to llm.generate should contain the technical expert tone text.
    call_kwargs = llm.generate.call_args
    prompt_text = call_kwargs.kwargs.get("prompt", "") or call_kwargs.args[0] if call_kwargs.args else ""
    expected_fragment = TONE_INSTRUCTIONS[TonePreset.TECHNICAL_EXPERT][:40]
    assert expected_fragment in prompt_text
