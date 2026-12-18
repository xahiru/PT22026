"""App-level tests: the UI builds under your installed Gradio, and the event handlers
behave (empty image, same model, normal run). No model downloads.
Run from hf_space/:  python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import classifier as c  # noqa: E402
from test_logic import fake_loader  # noqa: E402

c._default_loader = fake_loader  # no real downloads in tests
import app  # noqa: E402  (building the Blocks here also checks Gradio compatibility)


class AppTests(unittest.TestCase):
    def setUp(self):
        c.clear_cache()
        self.img = Image.new("RGB", (64, 64), (200, 100, 50))

    def test_ui_builds(self):
        self.assertIsNotNone(app.demo)

    def test_classify_ok(self):
        scores, info = app.classify_button(self.img, app.DEFAULT_MODEL)
        self.assertIn("Tabby", scores)
        self.assertIn("top guess", info)

    def test_button_without_image_shows_message(self):
        scores, info = app.classify_button(None, app.DEFAULT_MODEL)
        self.assertIsNone(scores)
        self.assertIn("upload an image", info)

    def test_auto_without_image_clears_silently(self):
        self.assertEqual(app.classify_auto(None, app.DEFAULT_MODEL), (None, ""))
        self.assertEqual(app.compare_auto(None, *app.MODEL_NAMES[:2]), (None, None, ""))

    def test_compare_same_model_message(self):
        a, b, info = app.compare_button(self.img, app.DEFAULT_MODEL, app.DEFAULT_MODEL)
        self.assertIsNone(a)
        self.assertIsNone(b)
        self.assertIn("different", info)

    def test_compare_ok(self):
        a, b, info = app.compare_button(self.img, *app.MODEL_NAMES[:2])
        self.assertTrue(a and b)
        self.assertIn("agree", info)

    def test_old_results_never_survive_an_error(self):
        scores, info = app.classify_auto(self.img, app.DEFAULT_MODEL)
        self.assertTrue(scores)
        scores, info = app.classify_button(None, app.DEFAULT_MODEL)
        self.assertIsNone(scores)  # stale chart cleared


if __name__ == "__main__":
    unittest.main()
