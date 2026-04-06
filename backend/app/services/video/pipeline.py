"""
Video Production Pipeline.
Generates video packages from content: TTS narration, visual storyboards,
scene descriptions, and rendered video output.

Cost-conscious approach:
- edge-tts for free TTS (Microsoft neural voices, good quality)
- Remotion for video composition (React-based, self-hosted)
- LLM for script refinement and visual prompts
"""
from __future__ import annotations

import json
import logging
import subprocess
import tempfile
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class VideoMode(str, Enum):
    AI_NARRATOR = "ai_narrator"        # Full AI-generated video with narration
    TALKING_HEAD_SCRIPT = "talking_head"  # Script for human to record
    VOICEOVER_VISUALS = "voiceover_visuals"  # AI voice + motion graphics
    LONG_FORM = "long_form"             # Extended video (5+ min)


class NarrationGender(str, Enum):
    MALE = "male"
    FEMALE = "female"


# edge-tts voice mapping — high quality neural voices
VOICE_MAP = {
    NarrationGender.MALE: {
        "en": "en-US-GuyNeural",
    },
    NarrationGender.FEMALE: {
        "en": "en-US-JennyNeural",
    },
}


@dataclass
class VideoScene:
    """A single scene in the video storyboard."""
    scene_number: int
    timestamp_start: str  # e.g., "0:00"
    timestamp_end: str
    narration_text: str
    visual_description: str
    visual_prompt: str  # For AI image generation
    b_roll_suggestion: str = ""
    on_screen_text: str = ""
    transition: str = "cut"  # cut, fade, slide


@dataclass
class VideoPackage:
    """Complete video production package."""
    title_options: list[str] = field(default_factory=list)
    seo_description: str = ""
    tags: list[str] = field(default_factory=list)
    thumbnail_ideas: list[str] = field(default_factory=list)
    full_script: str = ""
    scenes: list[VideoScene] = field(default_factory=list)
    voiceover_text: str = ""
    narration_audio_path: str | None = None
    estimated_duration_seconds: int = 0
    render_status: str = "pending"
    render_path: str | None = None


class TTSEngine:
    """Text-to-speech engine using edge-tts (free, high quality)."""

    async def synthesize(
        self,
        text: str,
        output_path: str,
        gender: NarrationGender = NarrationGender.MALE,
        language: str = "en",
        rate: str = "+0%",
    ) -> str:
        """Generate speech audio from text using edge-tts."""
        try:
            import edge_tts

            voice = VOICE_MAP[gender].get(language, VOICE_MAP[gender]["en"])
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(output_path)
            logger.info(f"TTS generated: {output_path}")
            return output_path
        except ImportError:
            logger.warning("edge-tts not installed. Install with: pip install edge-tts")
            return ""
        except Exception as e:
            logger.error(f"TTS synthesis failed: {e}")
            return ""

    async def synthesize_with_timestamps(
        self,
        text: str,
        output_dir: str,
        gender: NarrationGender = NarrationGender.MALE,
        language: str = "en",
    ) -> dict[str, Any]:
        """Generate speech with word-level timestamps for subtitle sync."""
        try:
            import edge_tts

            voice = VOICE_MAP[gender].get(language, VOICE_MAP[gender]["en"])
            communicate = edge_tts.Communicate(text, voice)

            audio_path = f"{output_dir}/narration.mp3"
            subtitle_path = f"{output_dir}/subtitles.vtt"

            subtitles = edge_tts.SubMaker()
            with open(audio_path, "wb") as audio_file:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_file.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        subtitles.feed(chunk)

            with open(subtitle_path, "w") as sub_file:
                sub_file.write(subtitles.generate_subs())

            return {
                "audio_path": audio_path,
                "subtitle_path": subtitle_path,
            }
        except Exception as e:
            logger.error(f"TTS with timestamps failed: {e}")
            return {}


class VideoStoryboardParser:
    """Parses LLM-generated video scripts into structured storyboard scenes."""

    def parse_script(self, script_text: str) -> list[VideoScene]:
        """Parse a formatted script into scene objects."""
        scenes = []
        current_scene = None
        scene_num = 0

        for line in script_text.split("\n"):
            line = line.strip()

            # Detect scene markers like "SCENE 1:", "## Scene 1", "[SCENE 1]"
            if any(marker in line.upper() for marker in ["SCENE", "HOOK", "INTRO", "DEEP DIVE", "IMPACT", "OUTRO"]):
                if current_scene:
                    scenes.append(current_scene)
                scene_num += 1
                current_scene = VideoScene(
                    scene_number=scene_num,
                    timestamp_start="",
                    timestamp_end="",
                    narration_text="",
                    visual_description="",
                    visual_prompt="",
                )

            elif current_scene:
                if "[VISUAL" in line.upper() or "[B-ROLL" in line.upper():
                    visual = line.replace("[VISUAL CUE]", "").replace("[B-ROLL]", "").strip(": ")
                    current_scene.visual_description += visual + " "
                elif "[ON-SCREEN" in line.upper():
                    current_scene.on_screen_text += line.replace("[ON-SCREEN TEXT]", "").strip(": ") + "\n"
                elif line and not line.startswith("#"):
                    current_scene.narration_text += line + " "

        if current_scene:
            scenes.append(current_scene)

        return scenes


class VideoPipeline:
    """
    Orchestrates the full video production pipeline.
    From script → storyboard → TTS → optional render.
    """

    def __init__(self, tts_engine: TTSEngine | None = None):
        self.tts = tts_engine or TTSEngine()
        self.parser = VideoStoryboardParser()

    async def generate_package(
        self,
        script_content: str,
        mode: VideoMode = VideoMode.AI_NARRATOR,
        gender: NarrationGender = NarrationGender.MALE,
        language: str = "en",
    ) -> VideoPackage:
        """Generate a complete video package from script content."""
        package = VideoPackage()

        # Parse the script into scenes
        package.scenes = self.parser.parse_script(script_content)
        package.full_script = script_content

        # Extract voiceover text from all scenes
        package.voiceover_text = " ".join(
            scene.narration_text.strip() for scene in package.scenes
        )

        # Estimate duration (avg speaking rate ~150 words/min)
        word_count = len(package.voiceover_text.split())
        package.estimated_duration_seconds = int((word_count / 150) * 60)

        # Generate TTS audio if in AI narrator or voiceover mode
        if mode in (VideoMode.AI_NARRATOR, VideoMode.VOICEOVER_VISUALS, VideoMode.LONG_FORM):
            if package.voiceover_text:
                with tempfile.TemporaryDirectory() as tmpdir:
                    result = await self.tts.synthesize_with_timestamps(
                        text=package.voiceover_text,
                        output_dir=tmpdir,
                        gender=gender,
                        language=language,
                    )
                    package.narration_audio_path = result.get("audio_path")

        return package

    async def render_video(
        self,
        package: VideoPackage,
        output_path: str,
        resolution: str = "1920x1080",
    ) -> str:
        """
        Render the final video using Remotion (if available) or create a basic composition.
        This is the most complex step and will be expanded in Phase 2.
        """
        # For MVP: Create video from audio + static visuals using ffmpeg
        # Production: Use Remotion for dynamic compositions
        logger.info("Video rendering is a Phase 2 feature. Package is ready for manual assembly.")
        package.render_status = "package_ready"
        return ""

    def export_storyboard(self, package: VideoPackage) -> dict[str, Any]:
        """Export storyboard as structured JSON for frontend display."""
        return {
            "title_options": package.title_options,
            "seo_description": package.seo_description,
            "tags": package.tags,
            "thumbnail_ideas": package.thumbnail_ideas,
            "estimated_duration": package.estimated_duration_seconds,
            "scenes": [
                {
                    "number": s.scene_number,
                    "start": s.timestamp_start,
                    "end": s.timestamp_end,
                    "narration": s.narration_text.strip(),
                    "visual": s.visual_description.strip(),
                    "on_screen_text": s.on_screen_text.strip(),
                    "visual_prompt": s.visual_prompt,
                }
                for s in package.scenes
            ],
        }
