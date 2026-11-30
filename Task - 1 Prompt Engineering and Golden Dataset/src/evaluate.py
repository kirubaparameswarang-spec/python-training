
import json
from pathlib import Path

from classifier import classify_ticket

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "golden.jsonl"


def load_golden_dataset():
    """Load test cases from the JSONL file."""

    records = []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def run_eval(version):
    """Evaluate a prompt version against the golden dataset."""

    dataset = load_golden_dataset()

    correct = 0
    total = len(dataset)

    print(f"\nEvaluating Prompt {version.upper()}")
    print("-" * 45)

    for index, item in enumerate(dataset, start=1):

        ticket = item["ticket"]
        expected = item["category"]

        try:
            predicted = classify_ticket(ticket, version)

            if predicted == expected:
                correct += 1
                result = "PASS"
            else:
                result = "FAIL"

            print(f"\nTest {index}: {result}")
            print(f"Expected: {expected}")
            print(f"Predicted: {predicted}")

        except Exception as error:
            print(f"\nTest {index}: ERROR")
            print(f"Reason: {error}")

    accuracy = (correct / total) * 100 if total else 0

    print("\n" + "=" * 45)
    print(f"Prompt Version: {version.upper()}")
    print(f"Correct: {correct}/{total}")
    print(f"Accuracy: {accuracy:.2f}%")
    print("=" * 45)

    return accuracy


if __name__ == "__main__":

    v1_accuracy = run_eval("v1")
    v2_accuracy = run_eval("v2")

    print("\nFINAL ACCURACY COMPARISON")
    print("-" * 45)
    print(f"V1 Accuracy: {v1_accuracy:.2f}%")
    print(f"V2 Accuracy: {v2_accuracy:.2f}%")
    print(
        f"Improvement: "
        f"{v2_accuracy - v1_accuracy:.2f} percentage points"
    )
