"""Pick an LLM provider from whichever API key is set, behind one Anthropic-style interface.

Free options (no card needed):
  GEMINI_API_KEY  - Google AI Studio key, free tier  (default model: gemini-3.8-flash)
  GROQ_API_KEY    - Groq key, free plan             (default model: openai/gpt-oss-120b)
Paid option:
  ANTHROPIC_API_KEY - Claude

If several keys are set, LLM_PROVIDER ("anthropic", "gemini" or "groq") chooses; otherwise the first
key found in the order Anthropic, Gemini, Groq is used. LLM_MODEL overrides the default model of a
Gemini or Groq provider.

Gemini and Groq are reached through their OpenAI-compatible endpoints. `OpenAICompatClient` converts
Anthropic-style calls (system prompt, tools with input_schema, tool_use / tool_result blocks) to the
OpenAI chat format and back, so the rest of the code calls `client.messages.create(...)` either way.
"""
from __future__ import annotations

import json
import os
from types import SimpleNamespace
from typing import Callable

PROVIDERS = {
    "gemini": {"key": "GEMINI_API_KEY", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
               "model": "gemini-3.8-flash", "label": "Google Gemini (free tier)"},
    "groq": {"key": "GROQ_API_KEY", "base_url": "https://api.groq.com/openai/v1",
             "model": "openai/gpt-oss-120b", "label": "Groq (free plan)"},
}


def _env(name: str, lookup: Callable[[str], str | None] | None) -> str | None:
    val = lookup(name) if lookup else None
    return val or os.getenv(name)


def make_client(lookup: Callable[[str], str | None] | None = None):
    """Return a client for the configured provider, or None when no key is set."""
    choice = (_env("LLM_PROVIDER", lookup) or "").strip().lower()
    order = [choice] if choice else ["anthropic", "gemini", "groq"]
    for name in order:
        if name == "anthropic":
            key = _env("ANTHROPIC_API_KEY", lookup)
            if key:
                import anthropic
                c = anthropic.Anthropic(api_key=key)
                c.provider_label, c.model_override = "Anthropic Claude", None
                return c
        elif name in PROVIDERS:
            p = PROVIDERS[name]
            key = _env(p["key"], lookup)
            if key:
                return OpenAICompatClient(key, p["base_url"], _env("LLM_MODEL", lookup) or p["model"], p["label"])
    return None


def describe(client, default_model: str) -> str:
    """Human label of the model actually used, for captions."""
    if client is None:
        return "no model (no API key set)"
    override = getattr(client, "model_override", None)
    return f"{getattr(client, 'provider_label', 'LLM')} · {override or default_model}"


class OpenAICompatClient:
    """Anthropic-shaped facade over an OpenAI-compatible chat endpoint."""

    def __init__(self, api_key: str, base_url: str, model: str, label: str):
        from openai import OpenAI
        self._oa = OpenAI(api_key=api_key, base_url=base_url)
        self.model_override = model
        self.provider_label = label
        self.messages = self  # so callers can use client.messages.create(...)

    # ---- request conversion ----
    @staticmethod
    def _tools(tools):
        return [{"type": "function", "function": {"name": t["name"], "description": t.get("description", ""),
                                                  "parameters": t.get("input_schema", {"type": "object", "properties": {}})}}
                for t in tools or []]

    @staticmethod
    def _messages(system: str | None, messages: list[dict]) -> list[dict]:
        out = [{"role": "system", "content": system}] if system else []
        for m in messages:
            content = m["content"]
            if isinstance(content, str):
                out.append({"role": m["role"], "content": content})
                continue
            if m["role"] == "assistant":
                text = "".join(b.get("text", "") for b in content if b.get("type") == "text")
                calls = [{"id": b["id"], "type": "function",
                          "function": {"name": b["name"], "arguments": json.dumps(b.get("input", {}))}}
                         for b in content if b.get("type") == "tool_use"]
                msg = {"role": "assistant", "content": text or None}
                if calls:
                    msg["tool_calls"] = calls
                out.append(msg)
            else:
                texts = [b.get("text", "") for b in content if b.get("type") == "text"]
                for b in content:
                    if b.get("type") == "tool_result":
                        c = b.get("content", "")
                        out.append({"role": "tool", "tool_call_id": b["tool_use_id"],
                                    "content": c if isinstance(c, str) else json.dumps(c)})
                if texts:
                    out.append({"role": "user", "content": "\n".join(texts)})
        return out

    # ---- the one method the app uses ----
    def create(self, model=None, max_tokens=1024, system=None, messages=(), tools=None, tool_choice=None, **_):
        kwargs = {"model": self.model_override, "messages": self._messages(system, list(messages)),
                  # reasoning models spend part of the budget thinking, so allow more room than Claude needs
                  "max_tokens": max(int(max_tokens) * 4, 2048)}
        if tools:
            kwargs["tools"] = self._tools(tools)
            if tool_choice and tool_choice.get("type") == "tool":
                # force a call; only the named tool is offered, so "required" means that tool
                kwargs["tools"] = [t for t in kwargs["tools"] if t["function"]["name"] == tool_choice["name"]]
                kwargs["tool_choice"] = "required"
        try:
            resp = self._oa.chat.completions.create(**kwargs)
        except Exception as ex:  # some endpoints reject tool_choice="required": fall back to "auto"
            if kwargs.get("tool_choice") != "required" or "400" not in str(getattr(ex, "status_code", "")) + str(ex):
                raise
            kwargs["tool_choice"] = "auto"
            kwargs["messages"][-1] = dict(kwargs["messages"][-1])
            kwargs["messages"][-1]["content"] = str(kwargs["messages"][-1].get("content") or "") + \
                f"\n\nAnswer only by calling the {kwargs['tools'][0]['function']['name']} tool."
            resp = self._oa.chat.completions.create(**kwargs)
        msg = resp.choices[0].message
        blocks = []
        if msg.content:
            blocks.append(SimpleNamespace(type="text", text=msg.content))
        for i, tc in enumerate(msg.tool_calls or []):
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            blocks.append(SimpleNamespace(type="tool_use", id=tc.id or f"call_{i}", name=tc.function.name, input=args))
        return SimpleNamespace(content=blocks)
