"""Optional GPU numeric statistics for the ZeroGPU deployment; CPU fallback locally."""

from __future__ import annotations

import os

import pandas as pd


def numeric_summary(state, column):
    if not state:
        raise ValueError("Load a dataset before computing a numeric summary.")
    if column not in state["audit"]["numeric"]:
        raise ValueError("Choose one of the detected numeric columns.")
    values = pd.to_numeric(state["original"][column].astype(str).str.strip(), errors="coerce")
    values = values.replace([float("inf"), float("-inf")], float("nan")).dropna()
    if values.empty:
        raise ValueError("This column has no finite numeric values.")
    if os.environ.get("SPACES_ZERO_GPU") == "1":
        import torch

        # The array is actually transferred to CUDA; all statistics below run on the GPU.
        tensor = torch.tensor(values.to_numpy(), dtype=torch.float64, device="cuda")
        scale = tensor.abs().max()
        normalized = tensor / torch.where(scale > 0, scale, torch.ones_like(scale))
        quantiles = (
            torch.quantile(
                normalized, torch.tensor([0.25, 0.5, 0.75], device="cuda", dtype=torch.float64)
            )
            * scale
        )
        numbers = [
            tensor.numel(),
            tensor.min().item(),
            tensor.max().item(),
            (normalized.mean() * scale).item(),
            quantiles[0].item(),
            quantiles[1].item(),
            quantiles[2].item(),
        ]
        backend = f"GPU / {torch.cuda.get_device_name(0)}"
    else:
        scale = float(values.abs().max()) or 1.0
        normalized = values / scale
        q = normalized.quantile([0.25, 0.5, 0.75]) * scale
        numbers = [
            len(values),
            values.min(),
            values.max(),
            normalized.mean() * scale,
            q.iloc[0],
            q.iloc[1],
            q.iloc[2],
        ]
        backend = "CPU / local pandas fallback"
    return pd.DataFrame(
        {
            "Statistic": [
                "Finite values",
                "Minimum",
                "Maximum",
                "Mean",
                "25th percentile",
                "Median",
                "75th percentile",
            ],
            "Value": [format(float(v), ".12g") for v in numbers],
            "Backend": [backend] * len(numbers),
        }
    )


if os.environ.get("SPACES_ZERO_GPU") == "1":
    import spaces

    run_numeric_summary = spaces.GPU(duration=15)(numeric_summary)
else:
    run_numeric_summary = numeric_summary
