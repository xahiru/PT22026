---
title: Digit Doodle
emoji: ✍️
colorFrom: violet
colorTo: indigo
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
pinned: false
license: mit
---

# Digit Doodle

![Digit Doodle](preview.png)

Draw a single digit with the mouse; a small neural network guesses which one it is.

No API keys, no GPU, no model download at runtime — the weights are a 0.8 MB
`.npz` file of plain float32 arrays, and the forward pass is twenty lines of
numpy. The whole Space boots in seconds and answers in milliseconds.

## What you see

- **The canvas** — a 360 × 360 drawing surface. The pen is armed on load, so you
  can start drawing straight away.
- **The verdict** — the predicted digit, how confident the net is, and the full
  ten-way probability distribution.
- **The network's input** — the 28 × 28 frame the pixels are resized into before
  they hit the first layer. This is the part people find most interesting: the
  messy drawing is cropped, scaled and re-centred before the model ever sees it.
- **Surprise me** — pulls a digit from the MNIST *test* set (never seen during
  training), paints it on the canvas and shows the true label next to the guess.

## How it works

1. Read the ink out of the canvas (alpha channel, or brightness when the canvas
   is opaque; light backgrounds are inverted so the stroke is always white).
2. Crop to the bounding box, scale the longest side to 20 px, drop it into a
   28 × 28 frame, then shift the centre of mass to the middle — the standard
   MNIST preparation, and worth several points of accuracy.
3. 784 → 256 → 128 → 10, ReLU between layers, softmax at the end (~235k weights,
   trained on 60,000 MNIST digits, early-stopped at ~98% accuracy).
4. Always answer 0–9, however strange the drawing. There is no "none of these"
   class, which is a nice way to show what a classifier does *not* know.

## Files

```
app.py           the Space: canvas, preprocessing, numpy forward pass, UI
model/digit_mlp.npz   trained weights (three weight matrices + three biases)
data/samples.npz      30 held-out MNIST test digits for the Surprise button
train_model.py   the offline training script (needs scikit-learn + internet)
requirements.txt runtime dependencies: gradio, numpy, pillow
```

`train_model.py` is documentation as much as code — rerunning it reproduces
`model/digit_mlp.npz` exactly.

## Deployed and running in Huggingface: 
**[https://huggingface.co/spaces/Mejbahuddin/digit-doodle](https://huggingface.co/spaces/Mejbahuddin/digit-doodle)**
