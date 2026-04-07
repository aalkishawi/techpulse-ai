"""
LLM Provider Abstraction Layer.
Supports multiple LLM backends (Claude, OpenAI, etc.) behind a unified interface.
This is a critical design decision: no vendor lock-in.
"""
from __future__ import annotations

import json
import logging
import time
from abc import ABC, abstractmethod
from enum import Enum
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GEMINI = "gemini"
    GROQ = "groq"


class ModelTier(str, Enum):
    """Cost tiers — use FAST for bulk work, STANDARD for quality, PREMIUM for critical analysis."""
    FAST = "fast"          # Haiku / GPT-4o-mini — cheap, good enough for summaries
    STANDARD = "standard"  # Sonnet / GPT-4o — balanced
    PREMIUM = "premium"    # Opus / GPT-4 — best quality for deep analysis


# Default model mappings per provider and tier
MODEL_MAP: dict[LLMProvider, dict[ModelTier, str]] = {
    LLMProvider.ANTHROPIC: {
        ModelTier.FAST: "claude-haiku-4-5-20251001",
        ModelTier.STANDARD: "claude-sonnet-4-6-20260414",
        ModelTier.PREMIUM: "claude-opus-4-6-20260414",
    },
    LLMProvider.OPENAI: {
        ModelTier.FAST: "gpt-4o-mini",
        ModelTier.STANDARD: "gpt-4o",
        ModelTier.PREMIUM: "gpt-4o",
    },
    LLMProvider.GEMINI: {
        ModelTier.FAST: "gemini-2.0-flash",
        ModelTier.STANDARD: "gemini-2.5-flash-preview-04-17",
        ModelTier.PREMIUM: "gemini-2.5-pro-preview-03-25",
    },
    LLMProvider.GROQ: {
        ModelTier.FAST: "llama-3.1-8b-instant",
        ModelTier.STANDARD: "llama-3.3-70b-versatile",
        ModelTier.PREMIUM: "llama-3.3-70b-versatile",
    },
}


@dataclass
class LLMResponse:
    content: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: int = 0
    raw_response: dict[str, Any] = field(default_factory=dict)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass
class LLMMessage:
    role: str  # "user", "assistant", "system"
    content: str | list[dict[str, Any]]  # text or multimodal content blocks


class BaseLLMClient(ABC):
    """Base class for LLM provider clients."""

    @abstractmethod
    async def generate(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        system_prompt: str | None = None,
        json_mode: bool = False,
    ) -> LLMResponse:
        ...

    @abstractmethod
    async def generate_with_vision(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        ...


class AnthropicClient(BaseLLMClient):
    """Claude API client."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self._client = None

    async def _get_client(self):
        if self._client is None:
            import anthropic
            self._client = anthropic.AsyncAnthropic(api_key=self.api_key)
        return self._client

    async def generate(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        system_prompt: str | None = None,
        json_mode: bool = False,
    ) -> LLMResponse:
        client = await self._get_client()
        model = MODEL_MAP[LLMProvider.ANTHROPIC][model_tier]

        # Convert messages to Anthropic format
        api_messages = []
        for msg in messages:
            if msg.role == "system":
                system_prompt = msg.content if isinstance(msg.content, str) else str(msg.content)
                continue
            api_messages.append({"role": msg.role, "content": msg.content})

        start = time.monotonic()
        kwargs: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": api_messages,
        }
        if system_prompt:
            kwargs["system"] = system_prompt

        response = await client.messages.create(**kwargs)
        latency = int((time.monotonic() - start) * 1000)

        content = response.content[0].text if response.content else ""
        if json_mode:
            # Try to extract JSON from response
            content = _extract_json(content)

        return LLMResponse(
            content=content,
            model=model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            latency_ms=latency,
        )

    async def generate_with_vision(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        # Anthropic supports vision natively via content blocks
        return await self.generate(messages, model_tier, max_tokens)


class OpenAIClient(BaseLLMClient):
    """OpenAI API client."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self._client = None

    async def _get_client(self):
        if self._client is None:
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(api_key=self.api_key)
        return self._client

    async def generate(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        system_prompt: str | None = None,
        json_mode: bool = False,
    ) -> LLMResponse:
        client = await self._get_client()
        model = MODEL_MAP[LLMProvider.OPENAI][model_tier]

        api_messages = []
        if system_prompt:
            api_messages.append({"role": "system", "content": system_prompt})
        for msg in messages:
            api_messages.append({"role": msg.role, "content": msg.content})

        start = time.monotonic()
        kwargs: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": api_messages,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        response = await client.chat.completions.create(**kwargs)
        latency = int((time.monotonic() - start) * 1000)

        content = response.choices[0].message.content or ""

        return LLMResponse(
            content=content,
            model=model,
            input_tokens=response.usage.prompt_tokens if response.usage else 0,
            output_tokens=response.usage.completion_tokens if response.usage else 0,
            latency_ms=latency,
        )

    async def generate_with_vision(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        return await self.generate(messages, model_tier, max_tokens)


class GroqClient(BaseLLMClient):
    """Groq API client — free tier with Llama 3. Very fast inference."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self._client = None

    async def _get_client(self):
        if self._client is None:
            from groq import AsyncGroq
            self._client = AsyncGroq(api_key=self.api_key)
        return self._client

    async def generate(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        system_prompt: str | None = None,
        json_mode: bool = False,
    ) -> LLMResponse:
        client = await self._get_client()
        model = MODEL_MAP[LLMProvider.GROQ][model_tier]

        api_messages = []
        if system_prompt:
            api_messages.append({"role": "system", "content": system_prompt})
        for msg in messages:
            if msg.role == "system":
                api_messages.insert(0, {"role": "system", "content": msg.content if isinstance(msg.content, str) else str(msg.content)})
            else:
                api_messages.append({"role": msg.role, "content": msg.content if isinstance(msg.content, str) else str(msg.content)})

        start = time.monotonic()
        kwargs: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": api_messages,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        response = await client.chat.completions.create(**kwargs)
        latency = int((time.monotonic() - start) * 1000)

        content = response.choices[0].message.content or ""
        return LLMResponse(
            content=content,
            model=model,
            input_tokens=response.usage.prompt_tokens if response.usage else 0,
            output_tokens=response.usage.completion_tokens if response.usage else 0,
            latency_ms=latency,
        )

    async def generate_with_vision(self, messages: list[LLMMessage], model_tier: ModelTier = ModelTier.STANDARD, max_tokens: int = 4096) -> LLMResponse:
        return await self.generate(messages, model_tier, max_tokens)


class GeminiClient(BaseLLMClient):
    """Google Gemini API client. Free tier: 15 RPM, 1M tokens/day."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self._client = None

    def _get_client(self):
        if self._client is None:
            from google import genai
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    async def generate(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        system_prompt: str | None = None,
        json_mode: bool = False,
    ) -> LLMResponse:
        from google.genai import types

        client = self._get_client()
        model = MODEL_MAP[LLMProvider.GEMINI][model_tier]

        # Build contents
        contents = []
        for msg in messages:
            if msg.role == "system":
                system_prompt = msg.content if isinstance(msg.content, str) else str(msg.content)
                continue
            role = "user" if msg.role == "user" else "model"
            text = msg.content if isinstance(msg.content, str) else str(msg.content)
            contents.append(types.Content(role=role, parts=[types.Part(text=text)]))

        config = types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )
        if system_prompt:
            config.system_instruction = system_prompt
        if json_mode:
            config.response_mime_type = "application/json"

        start = time.monotonic()
        # Use sync client in async context (Gemini SDK is sync)
        import asyncio
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            ),
        )
        latency = int((time.monotonic() - start) * 1000)

        content = response.text or ""
        if json_mode:
            content = _extract_json(content)

        input_tokens = getattr(response.usage_metadata, 'prompt_token_count', 0) or 0
        output_tokens = getattr(response.usage_metadata, 'candidates_token_count', 0) or 0

        return LLMResponse(
            content=content,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency,
        )

    async def generate_with_vision(
        self,
        messages: list[LLMMessage],
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        return await self.generate(messages, model_tier, max_tokens)


class LLMService:
    """
    Unified LLM service. All application code uses this — never calls providers directly.
    Handles provider selection, fallback, and token tracking.
    """

    def __init__(
        self,
        primary_provider: LLMProvider = LLMProvider.ANTHROPIC,
        anthropic_api_key: str | None = None,
        openai_api_key: str | None = None,
        gemini_api_key: str | None = None,
        groq_api_key: str | None = None,
    ):
        self.primary_provider = primary_provider
        self._clients: dict[LLMProvider, BaseLLMClient] = {}

        if anthropic_api_key:
            self._clients[LLMProvider.ANTHROPIC] = AnthropicClient(anthropic_api_key)
        if openai_api_key:
            self._clients[LLMProvider.OPENAI] = OpenAIClient(openai_api_key)
        if gemini_api_key:
            self._clients[LLMProvider.GEMINI] = GeminiClient(gemini_api_key)
        if groq_api_key:
            self._clients[LLMProvider.GROQ] = GroqClient(groq_api_key)

    def _get_client(self, provider: LLMProvider | None = None) -> BaseLLMClient:
        provider = provider or self.primary_provider
        if provider not in self._clients:
            available = list(self._clients.keys())
            if not available:
                raise RuntimeError("No LLM providers configured")
            provider = available[0]
        return self._clients[provider]

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        model_tier: ModelTier = ModelTier.STANDARD,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        provider: LLMProvider | None = None,
        json_mode: bool = False,
    ) -> LLMResponse:
        """Generate text from a prompt. Primary interface for all content generation."""
        client = self._get_client(provider)
        messages = [LLMMessage(role="user", content=prompt)]

        try:
            return await client.generate(
                messages=messages,
                model_tier=model_tier,
                max_tokens=max_tokens,
                temperature=temperature,
                system_prompt=system_prompt,
                json_mode=json_mode,
            )
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            # Try fallback provider
            fallback = self._get_fallback_client(provider)
            if fallback:
                logger.info("Attempting fallback provider")
                return await fallback.generate(
                    messages=messages,
                    model_tier=model_tier,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    system_prompt=system_prompt,
                    json_mode=json_mode,
                )
            raise

    async def analyze_image(
        self,
        image_data: str,  # base64 encoded
        prompt: str,
        media_type: str = "image/png",
        model_tier: ModelTier = ModelTier.STANDARD,
        provider: LLMProvider | None = None,
    ) -> LLMResponse:
        """Analyze an image using vision capabilities."""
        client = self._get_client(provider)

        # Build multimodal message
        content_blocks: list[dict[str, Any]] = [
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": image_data,
                },
            },
            {"type": "text", "text": prompt},
        ]
        messages = [LLMMessage(role="user", content=content_blocks)]
        return await client.generate_with_vision(messages, model_tier)

    def _get_fallback_client(self, failed_provider: LLMProvider | None) -> BaseLLMClient | None:
        failed = failed_provider or self.primary_provider
        for provider, client in self._clients.items():
            if provider != failed:
                return client
        return None


def _extract_json(text: str) -> str:
    """Extract JSON from LLM response that may contain markdown code blocks."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first and last lines (``` markers)
        json_lines = []
        in_block = False
        for line in lines:
            if line.strip().startswith("```") and not in_block:
                in_block = True
                continue
            if line.strip() == "```" and in_block:
                break
            if in_block:
                json_lines.append(line)
        text = "\n".join(json_lines)
    return text
