import json
import collections

path = "data/golden_30.jsonl"

with open(path, encoding="utf-8-sig") as file:
    rows = [json.loads(line) for line in file if line.strip()]

print("Total questions:", len(rows))
print("Sources:", dict(collections.Counter(r["source"] for r in rows)))
print(
    "Unanswerable questions:",
    sum(r["ground_truth"].strip() == "I don't know" for r in rows),
)
print("Fields:", list(rows[0].keys()))
print("First 5 page values:", [r["page"] for r in rows[:5]])
