import tempfile
import unittest
from pathlib import Path

from src.hasher import file_hash


class TestFileHash(unittest.TestCase):
    def test_same_content_produces_same_hash(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "sample.txt"
            file_path.write_text("Enterprise RAG", encoding="utf-8")

            first_hash = file_hash(file_path)
            second_hash = file_hash(file_path)

            self.assertEqual(first_hash, second_hash)

    def test_changed_content_produces_different_hash(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "sample.txt"

            file_path.write_text("Original content", encoding="utf-8")
            original_hash = file_hash(file_path)

            file_path.write_text("Updated content", encoding="utf-8")
            updated_hash = file_hash(file_path)

            self.assertNotEqual(original_hash, updated_hash)


if __name__ == "__main__":
    unittest.main()
