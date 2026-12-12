"""Thin wrapper around the LLM client (Claude, or free Gemini / Groq) so the rest of the engine can be tested offline."""
from __future__ import annotations

import os

CODING_MODEL = os.getenv("CODING_MODEL", "claude-haiku-5-5")      # bulk item coding
SYNTH_MODEL = os.getenv("SYNTH_MODEL", "claude-sonnet-5-5")       # synthesis and Q&A


def get_client(lookup=None):
    """Client for whichever key is set: ANTHROPIC_API_KEY (paid) or GEMINI_API_KEY / GROQ_API_KEY (free).
    `lookup` is an optional function name -> secret value (e.g. Streamlit secrets)."""
    from .providers import make_client
    return make_client(lookup)


def tool_call(client, model: str, system: str, user: str, tool: dict, max_tokens: int = 800) -> dict:
    """Force a single structured tool call and return its input dict."""
    resp = client.messages.create(
        model=model, max_tokens=max_tokens, system=system,
        tools=[tool], tool_choice={"type": "tool", "name": tool["name"]},
        messages=[{"role": "user", "content": user}],
    )
    for block in resp.content:
        if getattr(block, "type", None) == "tool_use":
            return dict(block.input)
    raise ValueError("model returned no tool call")


def text_call(client, model: str, system: str, user: str, max_tokens: int = 1500) -> str:
    resp = client.messages.create(
        model=model, max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(getattr(b, "text", "") for b in resp.content)
