"""
Pluggable vision backends — standard library only (no third-party HTTP dep).

- MockVisionBackend:       deterministic, offline, no API key (demos and tests).
- OpenRouterVisionBackend: real multimodal inference via any OpenRouter vision
                           model (OpenAI-compatible API), using only urllib.

Swap backends without touching tool logic — the tools depend on the `VisionBackend`
protocol, not a concrete provider.
"""
from __future__ import annotations

import base64
import json
import mimetypes
import os
import urllib.request
from typing import Optional, Protocol


class VisionBackend(Protocol):
    def analyze(self, image_ref: str, instruction: str) -> str: ...


def to_data_uri(image_ref: str) -> str:
    """Normalize an image reference the API can consume.

    Passes through http(s) URLs and existing data URIs; inlines a local file
    path as a base64 `data:` URI.
    """
    if image_ref.startswith(("http://", "https://", "data:")):
        return image_ref
    mime = mimetypes.guess_type(image_ref)[0] or "image/png"
    with open(image_ref, "rb") as fh:
        encoded = base64.b64encode(fh.read()).decode()
    return f"data:{mime};base64,{encoded}"


class MockVisionBackend:
    """Deterministic stand-in so the repo runs with zero deps and no API key."""

    def analyze(self, image_ref: str, instruction: str) -> str:
        text = instruction.lower()
        if "extract" in text and "text" in text:
            return "RECEIPT\nItem: sample\nTotal: 1,240.00\nDate: 2026-07-08"
        if "list the distinct" in text or "detect" in text:
            return "- document\n- table\n- logo"
        if "question about the image" in text:
            return "Yes — a total line is present. (mock)"
        return "A scanned business document with a header, a table, and a total line. (mock)"


class OpenRouterVisionBackend:
    """Real multimodal inference via OpenRouter (OpenAI-compatible), stdlib only.

    Requires the OPENROUTER_API_KEY environment variable (or pass api_key=).
    `model` is any vision-capable model id available on OpenRouter.
    """

    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(
        self,
        model: str = "google/gemini-2.0-flash-001",
        api_key: Optional[str] = None,
        timeout: int = 60,
    ):
        self.model = model
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        self.timeout = timeout
        if not self.api_key:
            raise RuntimeError("Set OPENROUTER_API_KEY (or pass api_key=) to use OpenRouter.")

    def analyze(self, image_ref: str, instruction: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": instruction},
                        {"type": "image_url", "image_url": {"url": to_data_uri(image_ref)}},
                    ],
                }
            ],
        }
        request = urllib.request.Request(
            self.API_URL,
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            data = json.loads(response.read().decode())
        return data["choices"][0]["message"]["content"]
