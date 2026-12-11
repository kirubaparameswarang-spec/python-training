import unittest

from src.access_control import get_accessible_chunks, route_question


class TestAccessControl(unittest.TestCase):
    def test_employee_cannot_access_hr_excel(self):
        chunks = get_accessible_chunks("employee")

        sources = [chunk.get("metadata", {}).get("source", "") for chunk in chunks]

        self.assertFalse(any("leave_records.xlsx" in source for source in sources))

    def test_hr_can_access_excel(self):
        chunks = get_accessible_chunks("hr")

        sources = [chunk.get("metadata", {}).get("source", "") for chunk in chunks]

        self.assertTrue(any("leave_records.xlsx" in source for source in sources))

    def test_invalid_role(self):
        with self.assertRaises(ValueError):
            get_accessible_chunks("guest")

    def test_policy_routing(self):
        self.assertEqual(route_question("What is the annual leave policy?"), "policy")

    def test_data_routing(self):
        self.assertEqual(route_question("What is Arun's leave balance?"), "data")

    def test_mixed_routing(self):
        self.assertEqual(
            route_question("What is the annual leave policy and Arun's balance?"),
            "mixed",
        )


if __name__ == "__main__":
    unittest.main()
