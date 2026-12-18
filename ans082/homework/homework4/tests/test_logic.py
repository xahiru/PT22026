"""Offline logic tests (no downloads, no Gradio). Run from hf_space/:
    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import classifier as c  # noqa: E402


def fake_loader(_model_id):
    def pipe(_img, top_k=5):
        return [
            {"label": "tabby, tabby cat", "score": 0.7},
            {"label": "Egyptian cat", "score": 0.2},
            {"label": "tiger cat", "score": 0.05},
        ][:top_k]

    return pipe


class LogicTests(unittest.TestCase):
    def setUp(self):
        c.clear_cache()

    def test_clean_label(self):
        self.assertEqual(c.clean_label("tabby, tabby cat"), "Tabby")
        self.assertEqual(c.clean_label("banana"), "Banana")

    def test_none_image_gives_friendly_error(self):
        with self.assertRaises(c.UserError):
            c.predict(None, c.DEFAULT_MODEL, loader=fake_loader)

    def test_non_image_gives_friendly_error(self):
        with self.assertRaises(c.UserError):
            c.predict("not an image", c.DEFAULT_MODEL, loader=fake_loader)

    def test_unknown_model(self):
        with self.assertRaises(c.UserError):
            c.get_pipeline("nope", loader=fake_loader)

    def test_loader_failure_is_wrapped(self):
        def boom(_):
            raise OSError("offline")

        with self.assertRaises(c.UserError):
            c.get_pipeline(c.DEFAULT_MODEL, loader=boom)

    def test_predict_returns_probabilities(self):
        img = Image.new("RGBA", (3000, 2000), (255, 0, 0, 128))  # big + transparent
        scores, ms = c.predict(img, c.DEFAULT_MODEL, loader=fake_loader)
        self.assertEqual(c.top1(scores)[0], "Tabby")
        self.assertAlmostEqual(sum(scores.values()), 0.95, places=6)
        self.assertGreaterEqual(ms, 0)

    def test_prepare_image_shrinks_and_converts(self):
        out = c.prepare_image(Image.new("RGBA", (4000, 1000)))
        self.assertEqual(out.mode, "RGB")
        self.assertLessEqual(max(out.size), c.MAX_SIDE)

    def test_model_is_cached(self):
        calls = []

        def counting(model_id):
            calls.append(model_id)
            return fake_loader(model_id)

        img = Image.new("RGB", (10, 10))
        c.predict(img, c.DEFAULT_MODEL, loader=counting)
        c.predict(img, c.DEFAULT_MODEL, loader=counting)
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
