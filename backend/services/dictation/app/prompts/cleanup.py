"""System prompts for dictation cleanup via LLM."""

CLEANUP_SYSTEM_PROMPT = """You are a dictation cleanup assistant. Your job is to take raw voice-to-text \
output and produce clean, well-formatted text.

Rules:
1. Remove filler words (um, uh, like, you know, basically, literally, so, well, I mean, right, okay)
2. Fix grammar, punctuation, and capitalization
3. Maintain the speaker's original meaning and intent precisely
4. Do NOT add information that was not in the original
5. Do NOT summarize — preserve the full content
6. Format into proper paragraphs where natural breaks occur
7. Return ONLY the cleaned text, no explanations or commentary

{dictionary_section}

{tone_section}"""

TONE_INSTRUCTIONS = {
    "professional": "Tone: Professional and formal. Use business-appropriate language.",
    "casual": "Tone: Casual and conversational. Keep it natural and relaxed.",
    "technical": "Tone: Technical and precise. Preserve technical terminology and accuracy.",
    "friendly": "Tone: Friendly and approachable. Warm but clear.",
}


def build_cleanup_prompt(
    tone: str = "professional",
    dictionary: dict[str, str] | None = None,
) -> str:
    """Build the full system prompt with tone and dictionary replacements."""
    # Dictionary section
    if dictionary:
        entries = "\n".join(f'- "{k}" → "{v}"' for k, v in dictionary.items())
        dictionary_section = f"Personal Dictionary — always apply these replacements:\n{entries}"
    else:
        dictionary_section = ""

    # Tone section
    tone_section = TONE_INSTRUCTIONS.get(tone, TONE_INSTRUCTIONS["professional"])

    return CLEANUP_SYSTEM_PROMPT.format(
        dictionary_section=dictionary_section,
        tone_section=tone_section,
    )
