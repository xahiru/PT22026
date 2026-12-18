"""Core logic for the ImageNet Classifier Studio (no UI code here).

Kept separate from app.py so it can be tested without Gradio.
Models are loaded lazily (on first use) and cached, so the Space starts fast.
"""
from __future__ import annotations

import os
import time
import traceback

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")  # Windows noise
from typing import Callable, Dict, Tuple

from PIL import Image

# Display name -> Hugging Face model id (both: ImageNet-1k, 1,000 classes, Apache-2.0)
MODELS: Dict[str, str] = {
    "ResNet-50 (Microsoft)": "microsoft/resnet-50",
    "ConvNeXt-Tiny (Facebook)": "facebook/convnext-tiny-224",
}
DEFAULT_MODEL = "ResNet-50 (Microsoft)"
TOP_K = 5
MAX_SIDE = 1024  # large photos are shrunk first: faster, same predictions

_cache: Dict[str, Callable] = {}


class UserError(Exception):
    """An error whose message is safe and helpful to show to the user."""


def _default_loader(model_id: str) -> Callable:
    # Imported here so that importing this module is instant and testable.
    from transformers import pipeline

    # CPU on purpose: no GPU quota for visitors, and these models are small and fast enough.
    # device="cpu" must be explicit: on ZeroGPU a CUDA device is only emulated outside
    # @spaces.GPU calls, and recent transformers versions would otherwise pick it automatically.
    return pipeline("image-classification", model=model_id, device="cpu")


def clear_cache() -> None:
    _cache.clear()


def get_pipeline(model_name: str, loader: Callable | None = None) -> Callable:
    if model_name not in MODELS:
        raise UserError(f"Unknown model: {model_name!r}. Please pick one from the list.")
    if model_name not in _cache:
        load = loader or _default_loader
        try:
            _cache[model_name] = load(MODELS[model_name])
        except Exception as exc:  # network down, disk full, ...
            raise UserError(
                "Could not load the model. Check the internet connection and try again. "
                f"({type(exc).__name__})"
            ) from exc
    return _cache[model_name]


def prepare_image(image) -> Image.Image:
    """Validate the input and return a small RGB PIL image."""
    if image is None:
        raise UserError("Please upload an image (or click an example) first.")
    if not isinstance(image, Image.Image):
        raise UserError("That file is not a readable image. Try a JPG or PNG.")
    img = image.convert("RGB")  # PNGs with transparency, grayscale, etc.
    if max(img.size) > MAX_SIDE:
        img.thumbnail((MAX_SIDE, MAX_SIDE))
    return img


def clean_label(raw: str) -> str:
    """'tabby, tabby cat' -> 'Tabby'. ImageNet labels list synonyms; keep the first."""
    first = raw.split(",")[0].strip()
    return first[:1].upper() + first[1:]


def predict(
    image, model_name: str, loader: Callable | None = None
) -> Tuple[Dict[str, float], float]:
    """Return ({label: probability} for the top-5, inference time in ms)."""
    img = prepare_image(image)
    pipe = get_pipeline(model_name, loader)
    start = time.perf_counter()
    try:
        results = pipe(img, top_k=TOP_K)
    except Exception as exc:
        traceback.print_exc()  # full details go to the Space Logs
        detail = str(exc).strip().replace("\n", " ")[:120]
        raise UserError(
            f"The model failed on this image ({type(exc).__name__}: {detail})."
        ) from exc
    elapsed_ms = (time.perf_counter() - start) * 1000

    scores: Dict[str, float] = {}
    for item in results:
        label = clean_label(item["label"])
        scores[label] = max(scores.get(label, 0.0), float(item["score"]))
    return scores, elapsed_ms


def top1(scores: Dict[str, float]) -> Tuple[str, float]:
    label = max(scores, key=scores.get)
    return label, scores[label]