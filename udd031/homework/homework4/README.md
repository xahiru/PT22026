---
title: Digit Doodle
emoji: ✍️
colorFrom: indigo
colorTo: purple
sdk: static
pinned: false
license: mit
---

# Digit Doodle

![Digit Doodle](preview.png)

Draw a single digit with the mouse; a small neural network guesses which one it is.
Everything runs in the browser tab — there is no backend and nothing is uploaded.

## Why a static page

A trained digit model is small enough to fit in a static file once the weights are
quantised. 235,146 parameters become a ~300 KB script, and the forward pass is
plain JavaScript: 784 inputs → 256 → 128 → 10, ReLU between the layers, softmax at
the end. That means the Space needs no compute at all, boots instantly, works
offline after the first load, and the drawing never leaves the device.

## What you see

- **The canvas** — a 360 × 360 drawing surface (mouse, trackpad or finger).
- **The verdict** — the predicted digit, how confident the net is, and the full
  ten-way probability distribution.
- **What the network sees** — the 28 × 28 frame the drawing is squeezed into
  before it reaches the first layer. This is the part people find most
  interesting: the messy drawing is cropped, scaled and re-centred first.
- **Surprise me** — paints a digit from the MNIST *test* set (never seen during
  training), then shows the true label next to the guess.

## How it works

1. Read the canvas back pixel by pixel and turn brightness into a 0–1 ink map.
2. Crop to the bounding box, scale the longest side to 20 px, drop it into a
   28 × 28 frame, shift the centre of mass to the middle — the standard MNIST
   preparation, and worth several points of accuracy.
3. Run the quantised network over those 784 numbers.
4. Always answer 0–9, however strange the drawing. There is no "none of these"
   class, which is a good way to show what a classifier does *not* know.

## Files

```
index.html      the whole app: canvas, preprocessing, inference, UI
model.js        int8 weights, base64-encoded (generated)
samples.js      30 held-out MNIST test digits for the surprise button (generated)
train_model.py  downloads MNIST, trains the network, saves model/digit_mlp.npz
export_web.py   quantises the weights into model.js and samples.js
deploy_space.py uploads this folder to a Static Space and writes homework2.txt
```

Accuracy: **98.1%** on the 10,000 MNIST test digits; the int8 quantisation costs
about a tenth of a point.
