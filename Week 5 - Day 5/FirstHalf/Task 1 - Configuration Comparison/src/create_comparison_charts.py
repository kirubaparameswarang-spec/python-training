import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"
CHARTS_DIR = BASE_DIR / "charts"

CHARTS_DIR.mkdir(exist_ok=True)

# Load RAGAS averages for all three variants
metrics = {}

for variant in ["A", "B", "C"]:
    file_path = RESULTS_DIR / f"variant_{variant}_test_ragas_averages.csv"
    df = pd.read_csv(file_path, index_col=0)
    metrics[variant] = df["average_score"]

ragas_df = pd.DataFrame(metrics)

# Chart 1: RAGAS metric comparison
ax = ragas_df.plot(kind="bar", figsize=(11, 6))
ax.set_title("RAGAS Metrics Comparison: Variants A, B and C")
ax.set_xlabel("RAGAS Metrics")
ax.set_ylabel("Average Score")
ax.set_ylim(0, 1.1)
ax.legend(title="Variant")
ax.grid(axis="y", alpha=0.3)
plt.xticks(rotation=20, ha="right")
plt.tight_layout()

ragas_path = CHARTS_DIR / "ragas_comparison.png"
plt.savefig(ragas_path, dpi=300)
plt.close()

# Load latency summaries
latency = {}

for variant in ["A", "B", "C"]:
    file_path = RESULTS_DIR / f"variant_{variant}_test_summary.json"
    with open(file_path, encoding="utf-8") as file:
        summary = json.load(file)

    latency[variant] = summary["average_latency_seconds"]

# Chart 2: Average latency comparison
plt.figure(figsize=(9, 5))
plt.bar(latency.keys(), latency.values())
plt.title("Average Response Latency Comparison")
plt.xlabel("Variant")
plt.ylabel("Average Latency (seconds)")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

latency_path = CHARTS_DIR / "latency_comparison.png"
plt.savefig(latency_path, dpi=300)
plt.close()

print("Charts created successfully:")
print(ragas_path)
print(latency_path)
