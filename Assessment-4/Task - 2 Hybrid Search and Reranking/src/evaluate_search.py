import csv
import json
from pathlib import Path

from hybrid_search import HybridSearch


BASE_DIR = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = BASE_DIR / "data" / "golden_questions.json"
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

RESULTS_PATH = RESULTS_DIR / "hit_at_3_results.csv"


def get_hybrid_chunk_index(engine, result):
    """Find the original chunk index for a hybrid result."""
    for index, chunk in enumerate(engine.chunks):
        if chunk["text"] == result["text"] and chunk["metadata"] == result["metadata"]:
            return index

    return None


def hit_at_3(retrieved_indices, expected_indices):
    return int(any(index in expected_indices for index in retrieved_indices))


def main():
    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))

    print("Loading search engine...")
    engine = HybridSearch()

    methods = ["BM25", "Vector", "Hybrid_Reranking"]
    totals = {method: 0 for method in methods}
    rows = []

    print("\nStarting Hit@3 evaluation...")
    print("Questions:", len(questions))

    for question in questions:
        query = question["question"]
        expected = question["expected_chunk_ids"]

        print(f"\nQuestion {question['id']}: {query}")

        # BM25 keyword retrieval
        bm25_results = engine.keyword_search(query, top_k=3)
        bm25_indices = [index for index, score in bm25_results]

        # Vector retrieval
        vector_results = engine.vector_search(query, top_k=3)
        vector_indices = [index for index, score in vector_results]

        # Hybrid retrieval with reranking
        hybrid_results = engine.search(query, retrieve_top=20, keep_top=3)

        hybrid_indices = [
            get_hybrid_chunk_index(engine, result) for result in hybrid_results
        ]
        hybrid_indices = [index for index in hybrid_indices if index is not None]

        retrieved = {
            "BM25": bm25_indices,
            "Vector": vector_indices,
            "Hybrid_Reranking": hybrid_indices,
        }

        row = {
            "question_id": question["id"],
            "question": query,
            "expected_chunk_ids": str(expected),
        }

        for method, indices in retrieved.items():
            hit = hit_at_3(indices, expected)
            totals[method] += hit
            row[method + "_Hit_at_3"] = hit

            print(f"{method}: {'HIT' if hit else 'MISS'} " f"| Retrieved: {indices}")

        rows.append(row)

    with RESULTS_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print("\n" + "=" * 55)
    print("FINAL HIT@3 RESULTS")
    print("=" * 55)

    for method in methods:
        score = totals[method] / len(questions) * 100
        print(f"{method}: {totals[method]}/{len(questions)} " f"({score:.1f}%)")

    print("\nDetailed results saved to:")
    print(RESULTS_PATH)


if __name__ == "__main__":
    main()
