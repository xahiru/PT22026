---
title: CrowdCast
emoji: 🚌
colorFrom: teal
colorTo: green
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
pinned: false
license: mit
---

# CrowdCast — bus crowding forecast

A small Gradio demo built for Homework 4. It serves a gradient-boosted
regression model that estimates how full a bus will be for a given route,
hour, weekday, weather and calendar context.

- `app.py` — the interface and prediction helpers
- `train_model.py` — builds the synthetic dataset and refits `model.pkl`
- `model.pkl` — the trained bundle loaded by the app (MAE ≈ 2 crowding points)