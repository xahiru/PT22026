---
title: ImageNet Classifier Studio
emoji: 🖼️
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
pinned: false
license: apache-2.0
short_description: Classify images with ResNet-50 or ConvNeXt-Tiny
---

# 🖼️ ImageNet Classifier Studio

A small Gradio app that tells you what is in a photo. Upload an image (or click an example),
pick a model, and get the **top-5 predictions** with confidence scores. A second tab runs
**two models side by side** and tells you whether they agree.

Built for **Professional Training (YNU), Homework 4**.
Author: Ansari Mohammad Esa (ID 20243120082).

## Features
- Two pretrained models: ResNet-50 and ConvNeXt-Tiny (both ImageNet-1k, 1,000 classes)
- Top-5 predictions as a confidence chart, plus inference time
- **Compare models** tab with an agree / disagree verdict
- Results update automatically when the image or the model changes
- Five clickable example photos
- Friendly messages for empty input, identical models or a failed model download
- Runs on CPU inside a free Hugging Face Space: no login, no GPU quota; models are loaded once and cached

## How to use
1. Open the **Classify** tab and upload a photo, use the webcam, or click an example.
2. Choose a model. The prediction appears automatically.
3. Open **Compare models** to see ResNet-50 and ConvNeXt-Tiny on the same photo.

*The first request for each model downloads its weights (about 100 MB), so it can take a minute.*

## How it works
The image is converted to RGB (and shrunk if it is very large), resized to 224 x 224 by the
model's image processor, and passed through the network with the Hugging Face
`transformers` `image-classification` pipeline. A softmax converts the 1,000 class scores
into probabilities and the five highest are displayed.

## Limitations
The models only know the 1,000 ImageNet classes. They cannot recognise people, text or
anything outside those classes, and a confident answer is not always a correct one.

## Run locally
```bash
pip install gradio transformers torch torchvision pillow
python app.py
```
(`requirements.txt` pins the versions needed by the free Hugging Face Space hardware.)
Tests: `python -m unittest discover -s tests -v` (offline logic) and `python test_smoke.py`
(real models, downloads about 216 MB).

## Credits
- [microsoft/resnet-50](https://huggingface.co/microsoft/resnet-50) (Apache-2.0)
- [facebook/convnext-tiny-224](https://huggingface.co/facebook/convnext-tiny-224) (Apache-2.0)
- Example photos from [Unsplash](https://unsplash.com)
- Built with [Gradio](https://gradio.app) and [Hugging Face Transformers](https://huggingface.co/docs/transformers)
