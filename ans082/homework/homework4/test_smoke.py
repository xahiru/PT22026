"""Real-model smoke test: classifies every example with both models and prints a table.
Run from hf_space/ (first run downloads ~216 MB of weights):
    python test_smoke.py
"""
import glob
import os

from PIL import Image

import classifier as c

HERE = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(HERE, "examples", "*.jpg")))
assert files, "No example images found in examples/"

print(f"{'image':<12}{'model':<28}{'top-1':<26}{'conf':>7}{'ms':>8}")
for path in files:
    img = Image.open(path)
    for model_name in c.MODELS:
        scores, ms = c.predict(img, model_name)
        label, p = c.top1(scores)
        print(f"{os.path.basename(path):<12}{model_name:<28}{label:<26}{p:>7.1%}{ms:>8.0f}")
        if os.path.basename(path) == "banana.jpg":
            assert "banana" in label.lower(), "banana photo should be recognised as a banana"
print("\nSmoke test finished OK")
