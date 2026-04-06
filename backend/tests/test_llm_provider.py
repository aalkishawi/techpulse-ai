"""Tests for the LLM provider abstraction layer."""
from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.llm_provider import (
    MODEL_MAP,
    AnthropicClient,
    BaseLLMClient,
    LLMMessage,
    LLMProvider,
    LLMResponse,
    LLMService,
    ModelTier,
    OpenAIClient,
    _extract_json,
)


# ---------- Provider selection ----------


@pytest.mark.asyncio
async def test_llm_service_selects_correct_provider():
    """Primary provider should be used when available."""
    service = LLMService(
        primary_provider=LLMProvider.ANTHROPIC,
        anthropic_api_key="fake-key",
        openai_api_key="fake-key",
    )
    client = service._get_client()
    assert isinstance(client, AnthropicClient)

    client2 = service._get_client(LLMProvider.OPENAI)
    assert isinstance(client2, OpenAIClient)


@pytest.mark.asyncio
async def test_llm_service_fallback_on_failure():
    """When primary fails, the service should try the fallback provider."""
    mock_anthropic = AsyncMock(spec=BaseLLMClient)
    mock_anthropic.generate.side_effect = RuntimeError("Anthropic down")

    mock_openai = AsyncMock(spec=BaseLLMClient)
    mock_openai.generate.return_value = LLMResponse(
        content="fallback response",
        model="gpt-4o",
        input_tokens=10,
        output_tokens=20,
        latency_ms=100,
    )

    service = LLMService(primary_provider=LLMProvider.ANTHROPIC)
    service._clients = {
        LLMProvider.ANTHROPIC: mock_anthropic,
        LLMProvider.OPENAI: mock_openai,
    }

    result = await service.generate(prompt="test prompt")
    assert result.content == "fallback response"
    mock_openai.generate.assert_called_once()


# ---------- AnthropicClient ----------


@pytest.mark.asyncio
async def test_anthropic_client_generate():
    """AnthropicClient.generate should call the Anthropic API and return LLMResponse."""
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Hello from Claude")]
    mock_response.usage = MagicMock(input_tokens=15, output_tokens=25)

    mock_sdk_client = AsyncMock()
    mock_sdk_client.messages.create = AsyncMock(return_value=mock_response)

    client = AnthropicClient(api_key="fake")
    client._client = mock_sdk_client

    result = await client.generate(
        messages=[LLMMessage(role="user", content="Hi")],
        model_tier=ModelTier.FAST,
    )

    assert result.content == "Hello from Claude"
    assert result.input_tokens == 15
    assert result.output_tokens == 25
    assert result.model == MODEL_MAP[LLMProvider.ANTHROPIC][ModelTier.FAST]


# ---------- OpenAIClient ----------


@pytest.mark.asyncio
async def test_openai_client_generate():
    """OpenAIClient.generate should call the OpenAI API and return LLMResponse."""
    mock_choice = MagicMock()
    mock_choice.message.content = "Hello from GPT"

    mock_usage = MagicMock(prompt_tokens=10, completion_tokens=20)

    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    mock_response.usage = mock_usage

    mock_sdk_client = AsyncMock()
    mock_sdk_client.chat.completions.create = AsyncMock(return_value=mock_response)

    client = OpenAIClient(api_key="fake")
    client._client = mock_sdk_client

    result = await client.generate(
        messages=[LLMMessage(role="user", content="Hi")],
        model_tier=ModelTier.STANDARD,
    )

    assert result.content == "Hello from GPT"
    assert result.input_tokens == 10
    assert result.output_tokens == 20
    assert result.model == MODEL_MAP[LLMProvider.OPENAI][ModelTier.STANDARD]


# ---------- Model tier mapping ----------


@pytest.mark.asyncio
async def test_model_tier_mapping():
    """Verify that every provider has a model for every tier."""
    for provider in LLMProvider:
        assert provider in MODEL_MAP, f"Missing provider {provider}"
        for tier in ModelTier:
            assert tier in MODEL_MAP[provider], f"Missing tier {tier} for {provider}"
            assert isinstance(MODEL_MAP[provider][tier], str)


# ---------- JSON extraction ----------


@pytest.mark.asyncio
async def test_extract_json_from_markdown_block():
    raw = '```json\n{"key": "value"}\n```'
    result = _extract_json(raw)
    parsed = json.loads(result)
    assert parsed == {"key": "value"}


@pytest.mark.asyncio
async def test_extract_json_plain():
    raw = '{"key": "value"}'
    result = _extract_json(raw)
    parsed = json.loads(result)
    assert parsed == {"key": "value"}
