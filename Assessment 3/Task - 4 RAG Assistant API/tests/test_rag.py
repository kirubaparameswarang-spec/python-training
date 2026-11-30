
import unittest
from unittest.mock import MagicMock, patch

from src.rag import RAGPipeline


class TestRAGPipeline(unittest.TestCase):

    def setUp(self):
        self.rag = RAGPipeline.__new__(RAGPipeline)

    def test_split_documents_respects_chunk_size(self):
        documents = [
            {
                "text": "This is a test sentence. " * 100,
                "page": 1
            }
        ]

        chunks = self.rag.split_documents(documents)

        self.assertGreater(len(chunks), 1)

        for chunk in chunks:
            self.assertLessEqual(len(chunk["text"]), 512)
            self.assertEqual(chunk["page"], 1)
            self.assertIn("id", chunk)

    def test_split_documents_preserves_page_metadata(self):
        documents = [
            {"text": "Page one content. " * 30, "page": 1},
            {"text": "Page two content. " * 30, "page": 2}
        ]

        chunks = self.rag.split_documents(documents)

        pages = {chunk["page"] for chunk in chunks}

        self.assertEqual(pages, {1, 2})

    def test_tokenize_removes_stop_words(self):
        words = self.rag.tokenize(
            "What is the camera Wi-Fi support?"
        )

        self.assertIn("wifi", words)
        self.assertNotIn("camera", words)  # Camera is a stop word
        self.assertNotIn("what", words)
        self.assertNotIn("the", words)

    def test_retrieve_returns_empty_when_collection_is_empty(self):
        self.rag.collection = MagicMock()
        self.rag.collection.count.return_value = 0

        result = self.rag.retrieve("What is the battery life?")

        self.assertEqual(result["documents"], [[]])
        self.assertEqual(result["metadatas"], [[]])

    def test_retrieve_returns_top_three_chunks(self):
        self.rag.collection = MagicMock()
        self.rag.collection.count.return_value = 4

        self.rag.embedding_model = MagicMock()
        self.rag.embedding_model.encode.return_value = [[0.1, 0.2]]

        self.rag.collection.query.return_value = {
            "documents": [[
                "Battery life is 10 hours.",
                "The camera supports Wi-Fi.",
                "Resolution is 4K.",
                "The device has night vision."
            ]],
            "metadatas": [[
                {"page": 1},
                {"page": 2},
                {"page": 3},
                {"page": 4}
            ]],
            "distances": [[0.1, 0.2, 0.3, 0.4]]
        }

        result = self.rag.retrieve(
            "What is the battery life?",
            top_k=3
        )

        self.assertEqual(len(result["documents"][0]), 3)
        self.assertEqual(len(result["metadatas"][0]), 3)
        self.assertEqual(len(result["hybrid_scores"][0]), 3)

        for metadata in result["metadatas"][0]:
            self.assertIn("page", metadata)


if __name__ == "__main__":
    unittest.main()
