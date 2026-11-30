
import unittest
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

# Add src folder to Python import path
SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

from extractor import extract_ticket


class FakeCompletions:
    def __init__(self):
        self.responses = iter([
            '{"customer_name":"John Smith","product":"Dell laptop",'
            '"issue_type":"Screen issue","urgency":8,'
            '"summary":"Screen flickering"}',

            '{"customer_name":"John Smith","product":"Dell laptop",'
            '"issue_type":"Screen issue","urgency":4,'
            '"summary":"Screen flickering"}'
        ])

    def create(self, **kwargs):
        content = next(self.responses)
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content=content)
                )
            ]
        )


class RetryTest(unittest.TestCase):

    # Test 1: Retry succeeds on the second attempt
    def test_retry_after_validation_error(self):
        fake_client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=FakeCompletions()
            )
        )

        with patch("extractor.client", fake_client):
            result = extract_ticket(
                "John Smith reports a Dell laptop issue."
            )

        self.assertTrue(result["success"])
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(result["data"]["urgency"], 4)

        print("\nRetry test passed!")

    # Test 2: Failure after three invalid attempts
    def test_failure_after_three_attempts(self):
        invalid_response = (
            '{"customer_name":"John Smith","product":"Dell laptop",'
            '"issue_type":"Screen issue","urgency":8,'
            '"summary":"Screen flickering"}'
        )

        fake_completions = SimpleNamespace(
            create=lambda **kwargs: SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content=invalid_response
                        )
                    )
                ]
            )
        )

        fake_client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=fake_completions
            )
        )

        with patch("extractor.client", fake_client):
            result = extract_ticket(
                "John Smith reports a Dell laptop issue."
            )

        self.assertFalse(result["success"])
        self.assertEqual(result["attempts"], 3)
        self.assertIn("Validation failed", result["error"])

        print("\nThree-attempt failure test passed!")


if __name__ == "__main__":
    unittest.main()
