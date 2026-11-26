import json
import unittest
from pathlib import Path

from src.main import load_prompt

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class PromptTests(unittest.TestCase):
    def test_v1_and_v2_exist_and_load(self):
        for version in (1, 2):
            prompt = load_prompt("classifier", version, ticket="Sample support ticket")
            self.assertIn("Sample support ticket", prompt)

    def test_v2_has_stricter_output_rules_and_examples(self):
        prompt = load_prompt("classifier", 2, ticket="Sample support ticket")
        self.assertIn("OUTPUT RULES:", prompt)
        self.assertIn("EXAMPLES:", prompt)
        self.assertIn("exactly one category", prompt)

    def test_golden_dataset_has_five_cases(self):
        dataset_path = PROJECT_ROOT / "tests" / "golden_dataset.json"
        dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
        self.assertEqual(len(dataset), 5)
        for item in dataset:
            self.assertIn(
                item["expected_category"], {"Billing", "Technical", "Account"}
            )


if __name__ == "__main__":
    unittest.main()
