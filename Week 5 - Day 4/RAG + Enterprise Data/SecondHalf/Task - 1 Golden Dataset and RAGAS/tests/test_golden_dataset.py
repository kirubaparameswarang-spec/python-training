import json
import unittest
from pathlib import Path
from collections import Counter


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "data" / "golden_30.jsonl"


class TestGoldenDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with DATASET_PATH.open(encoding="utf-8-sig") as file:
            cls.records = [json.loads(line) for line in file if line.strip()]

    def test_dataset_contains_30_questions(self):
        self.assertEqual(len(self.records), 30)

    def test_all_records_have_required_fields(self):
        required_fields = {
            "question",
            "ground_truth",
            "source",
            "page",
        }

        for record in self.records:
            self.assertEqual(set(record.keys()), required_fields)

    def test_five_unanswerable_questions(self):
        count = sum(record["ground_truth"] == "I don't know" for record in self.records)
        self.assertEqual(count, 5)

    def test_source_distribution(self):
        counts = Counter(
            (
                "PDF"
                if ".pdf" in record["source"].lower()
                else (
                    "CSV"
                    if ".csv" in record["source"].lower()
                    else "SQL" if ".db:" in record["source"].lower() else "OTHER"
                )
            )
            for record in self.records
        )

        self.assertEqual(counts["PDF"], 15)
        self.assertEqual(counts["CSV"], 8)
        self.assertEqual(counts["SQL"], 7)
        self.assertEqual(counts["OTHER"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
