import tempfile
import unittest
from pathlib import Path

from src.processor import process_csv


class TestCSVProcessor(unittest.TestCase):
    def test_csv_rows_are_converted_to_chunks(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "employees.csv"

            csv_path.write_text(
                "employee_id,name,department\n"
                "101,Aarav,Engineering\n"
                "102,Priya,HR\n",
                encoding="utf-8",
            )

            chunks = process_csv(csv_path)

            self.assertEqual(len(chunks), 2)
            self.assertIn("Aarav", chunks[0]["text"])
            self.assertIn("Priya", chunks[1]["text"])

    def test_csv_metadata_is_preserved(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "employees.csv"

            csv_path.write_text("employee_id,name\n" "101,Aarav\n", encoding="utf-8")

            chunks = process_csv(csv_path)
            metadata = chunks[0]["metadata"]

            self.assertEqual(metadata["source"], "employees.csv")
            self.assertEqual(metadata["source_type"], "csv")
            self.assertEqual(metadata["row"], 1)
            self.assertEqual(metadata["chunk"], 0)


if __name__ == "__main__":
    unittest.main()
