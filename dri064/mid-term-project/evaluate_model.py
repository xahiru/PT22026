import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
import evaluate
from datasets import load_dataset
from app import generate_summary

MODEL_ID = "sshleifer/distilbart-cnn-12-6"
N_SAMPLES = 20

data = load_dataset("abisee/cnn_dailymail", "3.0.0", split=f"test[:{N_SAMPLES}]")

predictions = [
    generate_summary(article, MODEL_ID, 30, 100)
    for article in data["article"]
]
references = data["highlights"]

scores = evaluate.load("rouge").compute(predictions=predictions, references=references)
lines = [f"Model: {MODEL_ID}", f"Samples: {N_SAMPLES}"]
lines += [f"{k}: {v:.4f}" for k, v in scores.items()]
print("\n".join(lines))
open("results.txt", "w").write("\n".join(lines))