"""
Offline demo — no MCP SDK, no API key, pure standard library.

    python3 examples/offline_demo.py

Exercises every tool against the deterministic MockVisionBackend, so the tool
logic is verifiable without network access or credentials.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vision_mcp import tools
from vision_mcp.backends import MockVisionBackend


def main() -> None:
    backend = MockVisionBackend()
    image = "sample.png"  # the mock does not read the file; any ref works offline

    print("=== Vision MCP tools (offline mock backend) ===")
    print("describe_image :", tools.describe_image(backend, image))
    print("extract_text   :\n" + tools.extract_text(backend, image))
    print("ask_image      :", tools.ask_image(backend, image, "Is there a total line?"))
    print("detect_items   :\n" + tools.detect_items(backend, image))


if __name__ == "__main__":
    main()
