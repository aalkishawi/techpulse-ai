# Prompt Library

All LLM prompts used by TechPulse AI are stored here as editable templates.
This allows prompt engineering without code changes.

## Structure
- `analysis/` — Prompts for content analysis (scoring, summarization, technical, business)
- `generation/` — Prompts for content generation (blog, LinkedIn, summary, newsletter, video, brief)
- `research/` — Prompts for research mode (signal detection, relevance scoring)
- `system/` — System prompts and persona definitions

## Template Variables
Prompts use Python format strings: `{variable_name}`
Available variables are documented at the top of each prompt file.
