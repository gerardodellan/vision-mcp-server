"""
MCP server exposing vision tools over stdio.

Run (after `pip install -r requirements.txt`):
    OPENROUTER_API_KEY=... python -m vision_mcp.server

Then register the command in any MCP client (Claude Desktop / Code, etc.).
Set VISION_MCP_MOCK=1 to run without an API key; VISION_MCP_MODEL to pick a model.
"""
from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from . import tools
from .backends import MockVisionBackend, OpenRouterVisionBackend

mcp = FastMCP("vision-mcp-server")


def _backend():
    if os.environ.get("VISION_MCP_MOCK") == "1":
        return MockVisionBackend()
    return OpenRouterVisionBackend(model=os.environ.get("VISION_MCP_MODEL", "google/gemini-2.0-flash-001"))


@mcp.tool()
def describe_image(image_ref: str, detail: str = "concise") -> str:
    """Describe an image (path, URL, or data URI). detail = 'concise' | 'full'."""
    return tools.describe_image(_backend(), image_ref, detail)


@mcp.tool()
def extract_text(image_ref: str) -> str:
    """Extract readable text (OCR-style) from an image, verbatim."""
    return tools.extract_text(_backend(), image_ref)


@mcp.tool()
def ask_image(image_ref: str, question: str) -> str:
    """Answer a question about an image; abstains when the image doesn't support it."""
    return tools.ask_image(_backend(), image_ref, question)


@mcp.tool()
def detect_items(image_ref: str, categories: str = "") -> str:
    """List distinct objects/items in an image (optionally scoped to categories)."""
    return tools.detect_items(_backend(), image_ref, categories)


def main() -> None:
    mcp.run()  # stdio transport


if __name__ == "__main__":
    main()
