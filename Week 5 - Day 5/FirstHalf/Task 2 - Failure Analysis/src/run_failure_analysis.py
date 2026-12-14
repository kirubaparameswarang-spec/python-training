import sys
import json
import csv
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TASK1 = ROOT.parent / "Task 1 - Configuration Comparison"
TASK1_SRC = TASK1 / "src"

sys.path.append(str(TASK1_SRC))

from retrieval import PDFRetrievalEngine  # noqa: E402
from generator import generate_answer  # noqa: E402


INPUT_JSONL = ROOT / "data" / "variant_B_test.jsonl"
WORST_CSV = ROOT / "results" / "worst_8_questions.csv"
OUTPUT_JSONL = ROOT / "results" / "variant_B_worst8_after.jsonl"


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def load_worst_questions(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return [row["question"] for row in csv.DictReader(file)]


def load_completed(path):
    if not path.exists():
        return {}

    records = load_jsonl(path)
    return {item["question"]: item for item in records}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--question", type=int, required=True, choices=range(1, 9))
    args = parser.parse_args()

    number = args.question

    print("Loading original Variant B results...")

    records = load_jsonl(INPUT_JSONL)
    worst_questions = load_worst_questions(WORST_CSV)

    question = worst_questions[number - 1]

    selected = next((item for item in records if item["question"] == question), None)

    if selected is None:
        raise ValueError("Question not found in original results.")

    completed = load_completed(OUTPUT_JSONL)

    if question in completed:
        print(f"Question {number}/8 is already completed.")
        print("Saved answer:", completed[question]["answer"])
        return

    print(f"\nProcessing Question {number}/8:")
    print(question)

    print("\nBuilding isolated Variant B retrieval index...")

    engine = PDFRetrievalEngine("B")

    # Keep Task 1's original index safe.
    engine.index_path = ROOT / "data" / "indexes" / "variant_B"

    build_info = engine.build()

    print("Chunks indexed:", build_info["chunks"])

    print("\nRetrieving relevant context...")

    retrieved = engine.retrieve(question, selected["source"])

    contexts = [result["text"] for result in retrieved]

    print("Retrieved chunks:", len(contexts))

    print("\nGenerating answer...")

    generated = generate_answer(question, contexts)

    updated = dict(selected)

    updated["contexts"] = contexts
    updated["answer"] = generated["answer"]
    updated["prompt_tokens"] = generated["prompt_tokens"]
    updated["completion_tokens"] = generated["completion_tokens"]
    updated["total_tokens"] = generated["total_tokens"]
    updated["model"] = generated["model"]

    updated["retrieval_metadata"] = [result["metadata"] for result in retrieved]

    OUTPUT_JSONL.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_JSONL.open("a", encoding="utf-8") as output:
        output.write(json.dumps(updated, ensure_ascii=False) + "\n")
        output.flush()

    print("\nQuestion completed successfully.")
    print("Question:", question)
    print("Answer:", generated["answer"])
    print("Retrieved chunks:", len(contexts))
    print("Saved to:", OUTPUT_JSONL)


if __name__ == "__main__":
    main()
