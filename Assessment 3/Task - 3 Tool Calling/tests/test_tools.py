
import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from tools import get_customer, get_order_status
from database import initialize_database


class ToolCallingTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        initialize_database()

    def test_get_customer_success(self):
        result = get_customer(1)
        self.assertEqual(result["name"], "John")

    def test_get_customer_not_found(self):
        result = get_customer(999)
        self.assertIn("error", result)

    def test_get_order_status_success(self):
        result = get_order_status(1042)
        self.assertEqual(
            result["status"],
            "Out for delivery"
        )

    def test_get_order_not_found(self):
        result = get_order_status(9999)
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
