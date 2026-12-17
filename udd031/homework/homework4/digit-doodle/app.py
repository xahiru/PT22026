"""Digit Doodle -- draw a number and a small neural network reads it.

The network was trained offline by train_model.py and saved as plain numpy
arrays, so this file only needs gradio, numpy and pillow to run.
"""

import base64
import io
import os

import gradio as gr
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
NET = np.load(os.path.join(HERE, "model", "digit_mlp.npz"))
SAMPLES = np.load(os.path.join(HERE, "data", "samples.npz"))

INK_THRESHOLD = 0.25
MIN_INK_PIXELS = 15


# ---------------------------------------------------------------- the model

def predict(image):
    """Forward pass through 784 -> 256 -> 128 -> 10. Returns probabilities."""
    act = image.reshape(-1)
    for layer, (weight, bias) in enumerate(
        [(NET["W1"], NET["b1"]), (NET["W2"], NET["b2"]), (NET["W3"], NET["b3"])], start=1
    ):
        act = act @ weight + bias
        if layer < 3:
            act = np.maximum(act, 0)
    act = np.exp(act - act.max())
    return act / act.sum()


# ---------------------------------------------------------- preprocessing

def to_ink_map(value):
    """Turn whatever the canvas hands over into a 0..1 map of where the ink is."""
    if isinstance(value, dict):
        for key in ("composite", "background"):
            layer = value.get(key)
            if layer is not None:
                value = layer
                break
    if isinstance(value, str):
        value = Image.open(value)
    if value is None:
        return None

    arr = np.asarray(value)
    if arr.ndim == 3 and arr.shape[2] == 4:
        alpha = arr[..., 3].astype(np.float32) / 255.0
        if alpha.min() < 0.98:  # transparent canvas, so alpha is the stroke itself
            return alpha

    if arr.ndim == 3:
        arr = arr[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    arr = arr.astype(np.float32)
    if arr.max() > 1.001:
        arr /= 255.0
    edges = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]])
    if edges.mean() > 0.5:  # white paper with dark ink -- flip it like MNIST
        arr = 1.0 - arr
    return arr


def to_mnist_frame(ink):
    """Crop the digit, shrink it into a 20x20 box and centre it in 28x28."""
    if ink is None:
        return None
    rows, cols = np.where(ink > INK_THRESHOLD)
    if rows.size < MIN_INK_PIXELS:
        return None

    box = ink[rows.min(): rows.max() + 1, cols.min(): cols.max() + 1]
    height, width = box.shape
    scale = 20.0 / max(height, width)
    size = (max(1, round(width * scale)), max(1, round(height * scale)))
    small = Image.fromarray((box * 255).astype(np.uint8)).resize(size, Image.LANCZOS)

    frame = np.zeros((28, 28), np.float32)
    top, left = (28 - size[1]) // 2, (28 - size[0]) // 2
    frame[top: top + size[1], left: left + size[0]] = np.asarray(small, np.float32) / 255.0

    mass = frame.sum()
    if mass > 0:
        yy, xx = np.indices(frame.shape)
        dy = 14 - int(round((yy * frame).sum() / mass))
        dx = 14 - int(round((xx * frame).sum() / mass))
        frame = np.roll(np.roll(frame, dy, axis=0), dx, axis=1)
    return frame


# ------------------------------------------------------------------ view

def thumbnail(frame):
    tile = (frame * 255).astype(np.uint8)
    big = Image.fromarray(tile).resize((112, 112), Image.NEAREST)
    buffer = io.BytesIO()
    big.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def bar(height, colour):
    return f'<span class="track"><span class="fill" style="width:{height:.1f}%;background:{colour}"></span></span>'


def panel(probs=None, truth=None, frame=None):
    if probs is None:
        return (
            '<div class="card"><div class="ghost">?</div>'
            '<div class="verdict">Draw a digit on the left</div>'
            '<div class="hint">One number, 0&ndash;9. Big, clear strokes work best.</div></div>'
        )

    top = int(probs.argmax())
    sure = probs[top] * 100
    mood = "very sure" if sure > 90 else "fairly sure" if sure > 65 else "guessing"

    rows = []
    for digit in range(10):
        value = probs[digit] * 100
        hot = digit == top
        rows.append(
            f'<div class="barrow{" hot" if hot else ""}"><span class="key">{digit}</span>'
            + bar(value, "#7c3aed" if hot else "#c4b5fd")
            + f'<span class="pct">{value:.0f}%</span></div>'
        )

    extra = f"<br/>True label was <b>{truth}</b>." if truth is not None else ""
    return (
        f'<div class="card"><div class="guess">{top}</div>'
        f'<div class="verdict">I read a <b>{top}</b></div>'
        f'<div class="hint">{sure:.1f}% confident &middot; {mood}</div></div>'
        f'<div class="bars">{"".join(rows)}</div>'
        f'<div class="foot"><img class="thumb" src="{thumbnail(frame)}" alt="model input"/>'
        f'<div class="foottext"><b>What the network sees</b><br/>'
        f"20 px digit centred in 28 &times; 28{extra}</div></div>"
    )


def read(value):
    frame = to_mnist_frame(to_ink_map(value))
    if frame is None:
        return panel()
    return panel(predict(frame), frame=frame)


def surprise():
    """Load a real (unseen) test image from MNIST and read it back."""
    index = int(np.random.randint(len(SAMPLES["labels"])))
    frame = SAMPLES["images"][index].reshape(28, 28).astype(np.float32) / 255.0

    # paint it on the canvas the same way a person would: dark ink on white paper
    canvas = np.full((360, 360, 3), 255, np.uint8)
    stamp = Image.fromarray((frame * 255).astype(np.uint8)).resize((300, 300), Image.LANCZOS)
    canvas[30:330, 30:330] = 255 - np.asarray(stamp, np.uint8)[..., None]
    return (
        Image.fromarray(canvas),
        panel(predict(frame), truth=int(SAMPLES["labels"][index]), frame=frame),
    )


def reset():
    return None, panel()


# ------------------------------------------------------------------- page

CSS = """
.gradio-container {max-width: 1040px !important;}
.hero {text-align:center; margin: 4px 0 20px;}
.hero h1 {font-size: 34px; margin-bottom: 6px; letter-spacing:-0.5px;}
.hero p {opacity:.7; margin:0;}
.card {background:#111827; color:#f9fafb; border-radius:18px; padding:22px 24px;
       text-align:center; min-height:170px; display:flex; flex-direction:column;
       align-items:center; justify-content:center; gap:2px;}
.card .guess {font-size:78px; font-weight:800; line-height:1; color:#a78bfa;}
.card .ghost {font-size:78px; font-weight:800; line-height:1; opacity:.2;}
.card .verdict {font-size:17px; margin-top:8px;}
.card .hint {font-size:13px; opacity:.6;}
.bars {display:flex; flex-direction:column; gap:6px; margin-top:18px;}
.barrow {display:flex; align-items:center; gap:10px; font-size:13px; opacity:.5;}
.barrow.hot {opacity:1; font-weight:700;}
.key {width:14px; text-align:right;}
.track {flex:1; height:10px; background:rgba(130,130,145,.12); border-radius:99px; overflow:hidden;}
.fill {display:block; height:100%; border-radius:99px;}
.pct {width:42px; text-align:right; font-variant-numeric: tabular-nums;}
.foot {display:flex; align-items:center; gap:14px; margin-top:18px;}
.thumb {width:84px; height:84px; border-radius:10px; image-rendering:pixelated; flex:none;}
.foottext {font-size:12.5px; line-height:1.5; opacity:.7;}
"""

ARM_PEN = """
<script>
  // Arm the pen as soon as the canvas exists, so the very first stroke counts.
  let tries = 0;
  function armPen() {
    const pen = document.querySelector('button[aria-label="Brush"]');
    if (pen && !pen.className.includes("highlight")) {
      const base = { bubbles: true, cancelable: true, composed: true,
                     pointerId: 1, pointerType: "mouse", isPrimary: true, buttons: 1 };
      pen.dispatchEvent(new PointerEvent("pointerdown", base));
      pen.dispatchEvent(new PointerEvent("pointerup", base));
      pen.dispatchEvent(new MouseEvent("click", base));
    }
    if (++tries < 15 && !(pen && pen.className.includes("highlight"))) {
      setTimeout(armPen, 600);
    }
  }
  setTimeout(armPen, 800);
  window.addEventListener("load", () => setTimeout(armPen, 800));
</script>
"""

REARM = "() => { setTimeout(() => { if (typeof armPen === 'function') armPen(); }, 250); }"

with gr.Blocks(title="Digit Doodle") as demo:
    gr.HTML(
        '<div class="hero"><h1>Digit Doodle</h1>'
        "<p>A tiny neural network reads the number you draw. No cloud, no API &mdash; "
        "784 pixels in, ten probabilities out.</p></div>"
    )

    with gr.Row():
        with gr.Column(scale=5, min_width=340):
            canvas = gr.Sketchpad(
                label="Draw here",
                height=360,
                brush=gr.Brush(colors=["#111827"], default_color="#111827", color_mode="fixed"),
                canvas_size=(360, 360),
            )
            with gr.Row():
                clear_btn = gr.Button("Clear", variant="secondary", size="lg")
                lucky_btn = gr.Button("Surprise me", variant="primary", size="lg")

        with gr.Column(scale=4, min_width=300):
            panel_html = gr.HTML(panel())

    with gr.Accordion("How it works", open=False):
        gr.Markdown(
            """
**1. Ink, not colour.** The canvas hands over a bitmap. I keep its alpha
channel (or, when the canvas is opaque, the brightness) and end up with a
0–1 map of where the pen went.

**2. Fitting the frame.** The digit is cropped to its bounding box, scaled so
its longest side is 20 px, and dropped into a 28×28 black square. Its centre
of mass is nudged to the middle — the same trick the original MNIST
preparation used, and it is worth several points of accuracy.

**3. The network.** 784 inputs → 256 → 128 → 10 scores, ReLU between the
layers, softmax at the end. About 235k weights, trained for a handful of
epochs on 60,000 MNIST digits; it lands around **98%** on the 10,000 test
digits it never saw.

**4. Honest limits.** It only knows digits. Rotate a digit far enough, split
it into odd disconnected pieces, or write something that is not a number,
and it will still answer 0–9 with a straight face.
"""
        )

    canvas.change(read, canvas, panel_html, show_progress="hidden")
    lucky_btn.click(
        surprise, None, [canvas, panel_html], show_progress="hidden", js=REARM
    )
    clear_btn.click(reset, None, [canvas, panel_html], show_progress="hidden", js=REARM)

if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft(primary_hue="violet"), css=CSS, head=ARM_PEN)
