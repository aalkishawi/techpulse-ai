"""Tests for the intelligence analysis pipeline."""
from __future__ import annotations

import json
from unittest.mock import AsyncMock, patch

import pytest

from app.services.analysis.analyzer import (
    AnalysisPipeline,
    AnalysisResult,
    BreakthroughScore,
)
from app.services.llm_provider import LLMResponse, LLMService, ModelTier


def _mock_llm_service() -> LLMService:
    """Return an LLMService with a mocked generate method."""
    service = LLMService.__new__(LLMService)
    service.primary_provider = "anthropic"
    service._clients = {}
    service.generate = AsyncMock()
    service.analyze_image = AsyncMock()
    return service


# ---------- Scoring ----------


@pytest.mark.asyncio
async def test_scoring_parses_json_response():
    """_score_content should correctly parse a well-formed JSON LLM response."""
    scoring_json = json.dumps({
        "novelty_score": 85,
        "technical_significance_score": 90,
        "commercial_impact_score": 70,
        "strategic_relevance_score": 60,
        "hype_score": 30,
        "category": "ai_ml",
        "tags": ["llm", "training"],
        "is_breakthrough": True,
        "region": "global",
        "one_line_summary": "A major step forward in LLM efficiency.",
        "why_it_matters": "This could reduce training costs significantly.",
        "hype_assessment": "Mostly substance with moderate media hype.",
    })

    llm = _mock_llm_service()
    llm.generate.return_value = LLMResponse(
        content=scoring_json, model="claude-haiku-4-5-20251001", input_tokens=100, output_tokens=200
    )

    pipeline = AnalysisPipeline(llm)
    result = await pipeline._score_content("Some tech content")

    assert result["category"] == "ai_ml"
    assert result["is_breakthrough"] is True
    assert result["scores"].novelty == 85.0
    assert result["scores"].hype_score == 30.0
    assert result["scores"].overall > 0


@pytest.mark.asyncio
async def test_scoring_handles_malformed_json():
    """When the LLM returns invalid JSON, scoring should fall back to defaults."""
    llm = _mock_llm_service()
    llm.generate.return_value = LLMResponse(
        content="This is not JSON at all.", model="test", input_tokens=0, output_tokens=0
    )

    pipeline = AnalysisPipeline(llm)
    result = await pipeline._score_content("Some content")

    # Should get default score values (50)
    assert result["scores"].novelty == 50.0
    assert result["category"] == "other"


# ---------- Summary generation ----------


@pytest.mark.asyncio
async def test_summary_generation():
    llm = _mock_llm_service()
    llm.generate.return_value = LLMResponse(
        content="## Short Summary\nBrief summary here.\n\n## Detailed Summary\nLonger detailed content.",
        model="test",
        input_tokens=0,
        output_tokens=0,
    )

    pipeline = AnalysisPipeline(llm)
    result = await pipeline._generate_summaries("Content to summarize")

    assert "Brief summary here" in result["short"]
    assert "Longer detailed content" in result["detailed"]


# ---------- Breakthrough score computation ----------


@pytest.mark.asyncio
async def test_breakthrough_score_computation():
    score = BreakthroughScore(
        novelty=80,
        technical_significance=90,
        commercial_impact=70,
        strategic_relevance=60,
        hype_score=0,
    )
    overall = score.compute_overall()

    # With zero hype: raw = 80*0.25 + 90*0.30 + 70*0.25 + 60*0.20 = 20+27+17.5+12 = 76.5
    assert overall == pytest.approx(76.5, abs=0.5)


@pytest.mark.asyncio
async def test_hype_penalty_reduces_overall_score():
    score_low_hype = BreakthroughScore(
        novelty=80, technical_significance=90, commercial_impact=70,
        strategic_relevance=60, hype_score=0,
    )
    score_low_hype.compute_overall()

    score_high_hype = BreakthroughScore(
        novelty=80, technical_significance=90, commercial_impact=70,
        strategic_relevance=60, hype_score=80,
    )
    score_high_hype.compute_overall()

    assert score_high_hype.overall < score_low_hype.overall


# ---------- Full pipeline ----------


@pytest.mark.asyncio
async def test_analysis_pipeline_full_run():
    """Run the complete pipeline with mocked LLM calls and verify all fields are populated."""
    scoring_json = json.dumps({
        "novelty_score": 75,
        "technical_significance_score": 80,
        "commercial_impact_score": 65,
        "strategic_relevance_score": 70,
        "hype_score": 25,
        "category": "quantum_computing",
        "tags": ["quantum", "error-correction"],
        "is_breakthrough": True,
        "region": "north_america",
        "one_line_summary": "Quantum error correction breakthrough.",
    })

    call_count = 0

    async def _mock_generate(**kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            # Scoring call
            return LLMResponse(content=scoring_json, model="fast", input_tokens=0, output_tokens=0)
        elif call_count == 2:
            # Summary call
            return LLMResponse(
                content="## Short Summary\nQuantum breakthrough.\n\n## Detailed Summary\nDetailed info.",
                model="standard", input_tokens=0, output_tokens=0,
            )
        elif call_count == 3:
            # Technical analysis
            return LLMResponse(
                content="Technical deep dive into quantum error correction.",
                model="standard", input_tokens=0, output_tokens=0,
            )
        else:
            # Business analysis
            return LLMResponse(
                content="Business impact is significant for the quantum computing industry.",
                model="standard", input_tokens=0, output_tokens=0,
            )

    llm = _mock_llm_service()
    llm.generate.side_effect = _mock_generate

    pipeline = AnalysisPipeline(llm)
    result = await pipeline.analyze(content="Quantum error correction content here.", title="Quantum Breakthrough")

    assert result.category == "quantum_computing"
    assert result.is_breakthrough is True
    assert result.scores.overall > 0
    assert result.short_summary != ""
    assert result.technical_analysis != ""
    assert result.business_analysis != ""
    assert "quantum" in result.tags
