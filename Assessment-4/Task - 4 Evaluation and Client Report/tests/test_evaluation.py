import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = PROJECT_DIR.parent

sys.path.insert(0, str(PROJECT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR / "Task - 2 Hybrid Search and Reranking" / "src"))

from evaluate_configs import answer_token_f1, evaluate_configuration  # noqa: E402


class FakeEngine:
    def __init__(self):
        self.chunks = [{"text": "Employees must use strong passwords.", "metadata": {}}]

    def vector_search(self, question, top_k=3):
        return [(0, 0.95)]


class TestEvaluationMetrics(unittest.TestCase):
    def test_perfect_token_f1(self):
        score = answer_token_f1(
            "Employees must use strong passwords", "Employees must use strong passwords"
        )
        self.assertEqual(score, 1.0)

    def test_partial_token_f1(self):
        score = answer_token_f1("strong passwords required", "strong passwords")
        self.assertAlmostEqual(score, 0.8)

    def test_empty_answer_f1(self):
        self.assertEqual(answer_token_f1("", "some answer"), 0.0)
        self.assertEqual(answer_token_f1("expected answer", ""), 0.0)

    @patch("evaluate_configs.evaluate_answer")
    def test_evaluation_summary(self, mock_answer):
        mock_answer.side_effect = [
            {"answer": "Employees must use strong passwords.", "abstained": False},
            {"answer": "I don't know.", "abstained": True},
        ]

        questions = [
            {
                "id": 1,
                "question": "What password rules apply?",
                "expected_chunk_ids": [0],
                "answerable": True,
                "expected_answer": "Employees must use strong passwords.",
            },
            {
                "id": 2,
                "question": "What is the unknown policy?",
                "expected_chunk_ids": [],
                "answerable": False,
                "expected_answer": "",
            },
        ]

        engine = FakeEngine()

        rows, summary = evaluate_configuration(
            engine, questions, engine.chunks, "Vector"
        )

        self.assertEqual(len(rows), 2)
        self.assertEqual(summary["answerable_questions"], 1)
        self.assertEqual(summary["hits_at_3"], 1)
        self.assertEqual(summary["hit_at_3"], 1.0)
        self.assertEqual(summary["correct_abstentions"], 1)
        self.assertEqual(summary["correct_abstention_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()
