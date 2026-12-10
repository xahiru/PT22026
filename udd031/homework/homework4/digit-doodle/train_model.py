"""Train the small digit classifier that ships with the app.

Run once, offline:  python train_model.py

The script downloads MNIST, fits a two-hidden-layer perceptron and writes
model/digit_mlp.npz (plain float32 arrays). Only this script needs
scikit-learn and an internet connection -- the Space itself runs on numpy.
"""

import gzip
import os
import urllib.request

import numpy as np
from sklearn.neural_network import MLPClassifier

MIRROR = "https://storage.googleapis.com/cvdf-datasets/mnist/"
CACHE = os.path.join("data", "mnist")
OUT = os.path.join("model", "digit_mlp.npz")

FILES = {
    "train_images": "train-images-idx3-ubyte.gz",
    "train_labels": "train-labels-idx1-ubyte.gz",
    "test_images": "t10k-images-idx3-ubyte.gz",
    "test_labels": "t10k-labels-idx1-ubyte.gz",
}


def download(name):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, FILES[name])
    if not os.path.exists(path):
        print(f"downloading {FILES[name]} ...")
        urllib.request.urlretrieve(MIRROR + FILES[name], path)
    with gzip.open(path, "rb") as f:
        blob = f.read()
    if name.endswith("images"):
        header = 16
        count = int.from_bytes(blob[4:8], "big")
        rows = int.from_bytes(blob[8:12], "big")
        cols = int.from_bytes(blob[12:16], "big")
        pixels = np.frombuffer(blob[header:], dtype=np.uint8)
        return pixels.reshape(count, rows * cols)
    count = int.from_bytes(blob[4:8], "big")
    return np.frombuffer(blob[8:], dtype=np.uint8)[:count]


def main():
    x_train = download("train_images") / 255.0
    y_train = download("train_labels")
    x_test = download("test_images") / 255.0
    y_test = download("test_labels")
    print(f"train {x_train.shape}, test {x_test.shape}")

    net = MLPClassifier(
        hidden_layer_sizes=(256, 128),
        activation="relu",
        alpha=1e-4,
        batch_size=128,
        learning_rate_init=1e-3,
        max_iter=40,
        early_stopping=True,
        n_iter_no_change=4,
        validation_fraction=0.1,
        random_state=0,
        verbose=True,
    )
    net.fit(x_train, y_train)
    print(f"accuracy on MNIST test set: {net.score(x_test, y_test):.4f}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    arrays = {}
    for i, (w, b) in enumerate(zip(net.coefs_, net.intercepts_), start=1):
        arrays[f"W{i}"] = w.astype(np.float32)
        arrays[f"b{i}"] = b.astype(np.float32)
    np.savez_compressed(OUT, **arrays)
    print(f"saved {OUT} ({os.path.getsize(OUT) / 1e6:.2f} MB, {len(arrays)} arrays)")

    # three held-out digits per class, for the "Surprise me" button
    rng = np.random.default_rng(7)
    pick = []
    for digit in range(10):
        pick.extend(rng.choice(np.where(y_test == digit)[0], 3, replace=False))
    pick = np.array(pick)
    np.savez_compressed(
        os.path.join("data", "samples.npz"),
        images=(x_test[pick] * 255).astype(np.uint8),
        labels=y_test[pick],
    )
    print(f"saved data/samples.npz ({len(pick)} test digits)")


if __name__ == "__main__":
    main()
