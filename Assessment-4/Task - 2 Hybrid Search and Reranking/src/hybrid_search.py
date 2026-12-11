import json
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder


BASE_DIR = Path(__file__).resolve().parent.parent

CHUNKS_PATH = (
    BASE_DIR.parent / "Task - 1 Multi-Format Ingestion" / "data" / "indexed_chunks.json"
)

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


class HybridSearch:
    def __init__(self, chunks=None):
        """
        Initialize hybrid search.

        If chunks are provided, use only those chunks.
        Otherwise, load the complete indexed dataset.
        """

        if chunks is None:
            print("Loading indexed chunks...")
            self.chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
        else:
            self.chunks = list(chunks)

        print("Chunks loaded:", len(self.chunks))

        print("Loading local embedding model...")
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)

        print("Loading local cross-encoder...")
        self.reranker = CrossEncoder(RERANKER_MODEL)

        self._build_indexes()

        print("Hybrid search is ready.")

    def _build_indexes(self):
        """Build vector embeddings and BM25 index for current chunks."""

        if not self.chunks:
            raise ValueError("No chunks available for indexing.")

        self.texts = [chunk["text"] for chunk in self.chunks]

        print("Creating vector embeddings...")
        self.embeddings = self.embedding_model.encode(
            self.texts, normalize_embeddings=True, show_progress_bar=True
        )

        print("Building BM25 index...")
        tokenized_texts = [text.lower().split() for text in self.texts]

        self.bm25 = BM25Okapi(tokenized_texts)

    def set_chunks(self, chunks):
        """
        Replace the indexed chunks and rebuild retrieval indexes.

        The embedding model and reranker remain loaded in memory.
        """

        self.chunks = list(chunks)

        print("\nSwitching accessible chunks...")
        print("Chunks available:", len(self.chunks))

        self._build_indexes()

    def keyword_search(self, query, top_k=20):
        tokens = query.lower().split()
        scores = self.bm25.get_scores(tokens)

        ranked = np.argsort(scores)[::-1][:top_k]

        return [(int(index), float(scores[index])) for index in ranked]

    def vector_search(self, query, top_k=20):
        query_embedding = self.embedding_model.encode(
            [query], normalize_embeddings=True
        )[0]

        scores = np.dot(self.embeddings, query_embedding)

        ranked = np.argsort(scores)[::-1][:top_k]

        return [(int(index), float(scores[index])) for index in ranked]

    def reciprocal_rank_fusion(self, keyword_results, vector_results, k=60):
        fused_scores = {}

        for results in [keyword_results, vector_results]:
            for rank, (index, score) in enumerate(results, start=1):
                fused_scores[index] = fused_scores.get(index, 0) + 1 / (k + rank)

        return sorted(fused_scores.items(), key=lambda item: item[1], reverse=True)

    def search(self, query, retrieve_top=20, keep_top=5):
        print("\nQuestion:", query)

        keyword_results = self.keyword_search(query, top_k=retrieve_top)

        vector_results = self.vector_search(query, top_k=retrieve_top)

        fused_results = self.reciprocal_rank_fusion(keyword_results, vector_results)

        candidates = fused_results[:retrieve_top]

        pairs = [(query, self.texts[index]) for index, score in candidates]

        rerank_scores = self.reranker.predict(pairs)

        reranked = sorted(
            zip(candidates, rerank_scores),
            key=lambda item: float(item[1]),
            reverse=True,
        )

        final_results = []

        for (index, rrf_score), rerank_score in reranked[:keep_top]:
            final_results.append(
                {
                    "text": self.chunks[index]["text"],
                    "metadata": self.chunks[index]["metadata"],
                    "rrf_score": float(rrf_score),
                    "rerank_score": float(rerank_score),
                }
            )

        return final_results


if __name__ == "__main__":
    search_engine = HybridSearch()

    question = "What is the annual leave policy HR-204?"

    results = search_engine.search(question, retrieve_top=20, keep_top=5)

    print("\nFINAL TOP RESULTS")

    for rank, result in enumerate(results, start=1):
        print(f"\nRank {rank}")
        print("Source:", result["metadata"]["source"])
        print("Location:", result["metadata"]["page_or_section"])
        print("Text:", result["text"][:250])
        print("Rerank score:", result["rerank_score"])
