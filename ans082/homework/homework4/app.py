"""ImageNet Classifier Studio - Homework 4 (Professional Training, YNU).

Upload a photo, pick a model, see the top-5 predictions.
A second tab compares two models side by side.
Results appear automatically when the image or the model changes.

Run locally:  python app.py   -> http://127.0.0.1:7860 (or the next free port)
"""
import os

# ZeroGPU (free GPU on Hugging Face Spaces): `spaces` must be imported first and at least one
# function must carry @spaces.GPU. Locally the package is absent, so GPU becomes a no-op.
try:
    import spaces

    @spaces.GPU(duration=10)
    def _zerogpu_probe():
        """Never called. ZeroGPU refuses to start a Space without one @spaces.GPU function.
        Our real inference runs on CPU on purpose, so anonymous visitors (e.g. the teacher)
        never run into the guest GPU quota."""
        return "ok"

except ImportError:  # running on your laptop: nothing to do
    pass


# Fix for "startup-events failed (code 502)": make localhost bypass the system
# proxy/VPN. Must be set BEFORE importing gradio. Harmless on Hugging Face Spaces.
os.environ["NO_PROXY"] = "127.0.0.1,localhost,0.0.0.0"
os.environ["no_proxy"] = "127.0.0.1,localhost,0.0.0.0"
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")  # Windows noise

import gradio as gr

from classifier import DEFAULT_MODEL, MODELS, UserError, get_pipeline, predict, top1

HERE = os.path.dirname(os.path.abspath(__file__))


def _find_example(name):
    """Look in examples/ first, then next to app.py (web uploads can flatten folders)."""
    for folder in ("examples", ""):
        path = os.path.join(HERE, folder, name)
        if os.path.exists(path):
            return path
    return None


EXAMPLES = [
    [path]
    for path in (
        _find_example(n) for n in ("dog.jpg", "cat.jpg", "banana.jpg", "coffee.jpg", "car.jpg")
    )
    if path
]
MODEL_NAMES = list(MODELS)
SECOND_MODEL = MODEL_NAMES[1] if len(MODEL_NAMES) > 1 else MODEL_NAMES[0]

NO_IMAGE_MSG = "⚠️ Please upload an image (or click an example) first."
SAME_MODEL_MSG = "⚠️ Pick two **different** models to compare."

HEADER = """
# 🖼️ ImageNet Classifier Studio
Upload a photo (or click an example), choose a model, and see its **top-5 guesses**
with confidence scores. Results appear automatically. Use the **Compare models** tab to see
where two models agree or disagree.

*The first run of each model downloads its weights (about 100 MB), so it can take a minute.*
"""

HOW_IT_WORKS = """
**What happens when you add an image**
1. The photo is converted to RGB and shrunk if it is very large.
2. The model's image processor resizes it to 224 x 224 pixels and normalises the colours.
3. The neural network outputs a score for each of the **1,000 ImageNet classes**.
4. A softmax turns the scores into probabilities and the **5 highest** are shown.

| Model | Type | Parameters | Trained on |
|---|---|---|---|
| ResNet-50 v1.5 (Microsoft) | Convolutional network with residual connections | about 25.6 M | ImageNet-1k |
| ConvNeXt-Tiny (Facebook) | Modernised convolutional network | about 28.6 M | ImageNet-1k |

**Limits:** the models only know the 1,000 ImageNet classes (animals, objects, foods,
vehicles...). They cannot recognise people, text or anything outside those classes, and a
confident answer is not always a correct one. Two models can disagree on the same photo,
which is exactly what the Compare tab shows.
"""

FOOTER = """
---
Models: [microsoft/resnet-50](https://huggingface.co/microsoft/resnet-50) and
[facebook/convnext-tiny-224](https://huggingface.co/facebook/convnext-tiny-224) (Apache-2.0).
Example photos from [Unsplash](https://unsplash.com).
Built by Ansari Mohammad Esa (ID 20243120082) for Professional Training, YNU.
"""


def _info(model_name, scores, ms):
    label, p = top1(scores)
    return f"**{model_name}** · top guess: **{label}** ({p:.1%}) · inference {ms:.0f} ms"


def _classify(image, model_name, silent):
    """silent=True: used by automatic events, so an empty image just clears the page."""
    if image is None:
        return None, "" if silent else NO_IMAGE_MSG
    try:
        scores, ms = predict(image, model_name)
    except UserError as err:
        return None, f"⚠️ {err}"
    return scores, _info(model_name, scores, ms)


def classify_button(image, model_name):
    return _classify(image, model_name, silent=False)


def classify_auto(image, model_name):
    return _classify(image, model_name, silent=True)


def _compare(image, model_a, model_b, silent):
    if image is None:
        return None, None, "" if silent else NO_IMAGE_MSG
    if model_a == model_b:
        return None, None, SAME_MODEL_MSG
    try:
        scores_a, ms_a = predict(image, model_a)
        scores_b, ms_b = predict(image, model_b)
    except UserError as err:
        return None, None, f"⚠️ {err}"
    (la, pa), (lb, pb) = top1(scores_a), top1(scores_b)
    if la == lb:
        verdict = f"✅ **Both models agree:** {la}."
    else:
        verdict = f"⚠️ **The models disagree:** {model_a} says *{la}*, {model_b} says *{lb}*."
    info = (
        f"{verdict}\n\n"
        f"- {model_a}: {pa:.1%} confidence, {ms_a:.0f} ms\n"
        f"- {model_b}: {pb:.1%} confidence, {ms_b:.0f} ms"
    )
    return scores_a, scores_b, info


def compare_button(image, model_a, model_b):
    return _compare(image, model_a, model_b, silent=False)


def compare_auto(image, model_a, model_b):
    return _compare(image, model_a, model_b, silent=True)


# On a Hugging Face Space, load both models once at startup (fast downloads there) so the
# first visitor does not wait. Locally models still load lazily on first use.
if os.environ.get("SPACE_ID"):
    for _name in MODEL_NAMES:
        try:
            get_pipeline(_name)
        except UserError as _err:
            print(f"Preload of {_name} failed, will retry on first use: {_err}")


with gr.Blocks(title="ImageNet Classifier Studio") as demo:
    gr.Markdown(HEADER)

    with gr.Tabs():
        with gr.Tab("Classify"):
            with gr.Row():
                with gr.Column():
                    image_1 = gr.Image(
                        type="pil", label="Your image", sources=["upload", "webcam"]
                    )
                    model_1 = gr.Dropdown(
                        choices=MODEL_NAMES, value=DEFAULT_MODEL, label="Model"
                    )
                    run_1 = gr.Button("Classify", variant="primary")
                with gr.Column():
                    out_1 = gr.Label(num_top_classes=5, label="Top-5 predictions")
                    info_1 = gr.Markdown()
            if EXAMPLES:
                gr.Examples(examples=EXAMPLES, inputs=[image_1], label="Try an example")
            io_1 = [image_1, model_1]
            run_1.click(classify_button, io_1, [out_1, info_1])
            image_1.change(classify_auto, io_1, [out_1, info_1])
            model_1.change(classify_auto, io_1, [out_1, info_1])

        with gr.Tab("Compare models"):
            image_2 = gr.Image(type="pil", label="Your image", sources=["upload", "webcam"])
            with gr.Row():
                model_a = gr.Dropdown(choices=MODEL_NAMES, value=DEFAULT_MODEL, label="Model A")
                model_b = gr.Dropdown(choices=MODEL_NAMES, value=SECOND_MODEL, label="Model B")
            run_2 = gr.Button("Compare", variant="primary")
            with gr.Row():
                out_a = gr.Label(num_top_classes=5, label="Model A: top-5")
                out_b = gr.Label(num_top_classes=5, label="Model B: top-5")
            info_2 = gr.Markdown()
            if EXAMPLES:
                gr.Examples(examples=EXAMPLES, inputs=[image_2], label="Try an example")
            io_2 = [image_2, model_a, model_b]
            run_2.click(compare_button, io_2, [out_a, out_b, info_2])
            image_2.change(compare_auto, io_2, [out_a, out_b, info_2])
            model_a.change(compare_auto, io_2, [out_a, out_b, info_2])
            model_b.change(compare_auto, io_2, [out_a, out_b, info_2])

    with gr.Accordion("How it works and its limits", open=False):
        gr.Markdown(HOW_IT_WORKS)

    gr.Markdown(FOOTER)

if __name__ == "__main__":
    demo.launch()
