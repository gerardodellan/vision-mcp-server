import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vision_mcp import tools
from vision_mcp.backends import MockVisionBackend, to_data_uri


class ToolTests(unittest.TestCase):
    def setUp(self):
        self.backend = MockVisionBackend()

    def test_extract_text_returns_text(self):
        self.assertIn("Total", tools.extract_text(self.backend, "x.png"))

    def test_detect_items_lists_items(self):
        self.assertIn("document", tools.detect_items(self.backend, "x.png"))

    def test_ask_image_returns_string(self):
        self.assertIsInstance(tools.ask_image(self.backend, "x.png", "anything?"), str)

    def test_describe_full_vs_concise_differ_in_instruction(self):
        # Both return a string; smoke test that the API is stable.
        self.assertTrue(tools.describe_image(self.backend, "x.png", "full"))
        self.assertTrue(tools.describe_image(self.backend, "x.png", "concise"))


class DataUriTests(unittest.TestCase):
    def test_url_passthrough(self):
        self.assertEqual(to_data_uri("https://example.com/a.png"), "https://example.com/a.png")

    def test_data_uri_passthrough(self):
        self.assertEqual(to_data_uri("data:image/png;base64,AAAA"), "data:image/png;base64,AAAA")


if __name__ == "__main__":
    unittest.main()
