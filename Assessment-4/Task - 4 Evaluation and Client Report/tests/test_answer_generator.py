import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

from answer_generator import (  # noqa: E402
    repair_ocr,
    normalize,
    extract_arun_leave_balance,
    generate_answer,
    evaluate_answer,
)


class TestAnswerGenerator(unittest.TestCase):
    def test_ocr_repair(self):
        text = "Emergencyexitsmust remain clear."
        result = repair_ocr(text)
        self.assertIn("Emergency exits must", result)

    def test_text_normalization(self):
        result = normalize("Employee_Name: Arun!")
        self.assertIn("employee", result)
        self.assertIn("arun", result)

    def test_arun_leave_balance(self):
        question = "How much leave does Arun have?"
        retrieved = [{"text": "Employee_Name: Arun | Leave_Balance: 12"}]

        result = extract_arun_leave_balance(question, retrieved)

        self.assertEqual(result, "Arun has 12 days of leave remaining.")

    def test_answer_from_retrieved_evidence(self):
        question = "What security password rules apply?"
        retrieved = [
            {
                "text": (
                    "Employees must use strong passwords "
                    "and credentials for account security."
                )
            }
        ]

        result = generate_answer(question, retrieved)

        self.assertIn("strong passwords", result)

    def test_abstention_without_evidence(self):
        result = evaluate_answer("What is the company policy?", [])

        self.assertEqual(result["answer"], "I don't know.")
        self.assertTrue(result["abstained"])


if __name__ == "__main__":
    unittest.main()
