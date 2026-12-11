import csv
import json
import os
import re
import sys
from pathlib import Path

# Use cached Hugging Face models only.
os.environ["HF_HUB_OFFLINE"] = "1"

PROJECT_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = PROJECT_DIR.parent

DATASET_PATH = PROJECT_DIR / "data" / "golden_dataset.json"
RESULTS_DIR = PROJECT_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

CHUNKS_PATH = (
    ROOT_DIR / "Task - 1 Multi-Format Ingestion" / "data" / "indexed_chunks.json"
)

HYBRID_MODULE = ROOT_DIR / "Task - 2 Hybrid Search and Reranking" / "src"

# Import the local answer generator and hybrid search.
sys.path.insert(0, str(PROJECT_DIR / "src"))
sys.path.insert(0, str(HYBRID_MODULE))

from answer_generator import evaluate_answer  # noqa: E402
from hybrid_search import HybridSearch  # noqa: E402


def load_dataset():
    with open(DATASET_PATH, encoding="utf-8") as file:
        return json.load(file)


def load_chunks():
    with open(CHUNKS_PATH, encoding="utf-8") as file:
        return json.load(file)


def get_chunk_id(result, chunks):
    """Match a retrieved result to its original chunk ID."""
    for index, chunk in enumerate(chunks):
        if chunk["text"] == result["text"] and chunk["metadata"] == result["metadata"]:
            return index

    return None


def vector_only_search(engine, question, top_k=3):
    results = engine.vector_search(question, top_k=top_k)

    return [
        {
            "chunk_id": index,
            "score": score,
            "text": engine.chunks[index]["text"],
        }
        for index, score in results
    ]


def hybrid_search(engine, question, top_k=3):
    results = engine.search(question, retrieve_top=20, keep_top=top_k)

    output = []

    for result in results:
        chunk_id = get_chunk_id(result, engine.chunks)

        output.append(
            {
                "chunk_id": chunk_id,
                "score": result["rerank_score"],
                "text": result["text"],
            }
        )

    return output


def answer_token_f1(expected, generated):
    """Calculate token-overlap F1 between expected and generated answers."""
    expected_tokens = set(re.findall(r"\b[a-z0-9]+\b", expected.lower()))
    generated_tokens = set(re.findall(r"\b[a-z0-9]+\b", generated.lower()))

    if not expected_tokens or not generated_tokens:
        return 0.0

    overlap = expected_tokens.intersection(generated_tokens)

    precision = len(overlap) / len(generated_tokens)
    recall = len(overlap) / len(expected_tokens)

    if precision + recall == 0:
        return 0.0

    return 2 * precision * recall / (precision + recall)


def evaluate_configuration(engine, questions, chunks, config_name):
    rows = []

    answerable_hits = 0
    answerable_total = 0

    answer_matches = 0

    unanswerable_correct = 0
    unanswerable_total = 0

    for item in questions:
        question_id = item["id"]
        question = item["question"]
        expected_ids = set(item["expected_chunk_ids"])
        answerable = item["answerable"]

        print(f"\n{config_name} - Question {question_id}: {question}")

        if config_name == "Vector":
            results = vector_only_search(engine, question, top_k=3)
        else:
            results = hybrid_search(engine, question, top_k=3)

        retrieved_ids = [
            result["chunk_id"] for result in results if result["chunk_id"] is not None
        ]

        hit = bool(expected_ids.intersection(retrieved_ids))

        # Generate an answer from the retrieved context.
        answer_result = evaluate_answer(question, results)

        generated_answer = answer_result["answer"]
        abstained = answer_result["abstained"]

        answer_match = ""
        answer_f1 = ""

        correct_abstention = ""

        if answerable:
            answerable_total += 1

            if hit:
                answerable_hits += 1

            answer_f1 = answer_token_f1(item["expected_answer"], generated_answer)

            answer_match = generated_answer != "I don't know." and answer_f1 >= 0.80

            if answer_match:
                answer_matches += 1

        else:
            unanswerable_total += 1

            correct_abstention = abstained

            if correct_abstention:
                unanswerable_correct += 1

        rows.append(
            {
                "question_id": question_id,
                "question": question,
                "configuration": config_name,
                "answerable": answerable,
                "expected_chunk_ids": ",".join(map(str, sorted(expected_ids))),
                "retrieved_chunk_ids": ",".join(map(str, retrieved_ids)),
                "hit_at_3": hit if answerable else "",
                "expected_answer": item["expected_answer"],
                "generated_answer": generated_answer,
                "answer_token_f1": (round(answer_f1, 4) if answerable else ""),
                "answer_match": answer_match,
                "abstained": abstained,
                "correct_abstention": correct_abstention,
                "retrieved_context": " | ".join(result["text"] for result in results),
            }
        )

        print("Retrieved chunk IDs:", retrieved_ids)
        print("Hit@3:", hit if answerable else "Not applicable")
        print("Generated answer:", generated_answer)

        if answerable:
            print("Answer token F1:", round(answer_f1, 4))
            print("Answer match:", answer_match)
        else:
            print("Correct abstention:", correct_abstention)

    hit_rate = answerable_hits / answerable_total if answerable_total else 0

    answer_match_rate = answer_matches / answerable_total if answerable_total else 0

    abstention_rate = (
        unanswerable_correct / unanswerable_total if unanswerable_total else 0
    )

    summary = {
        "configuration": config_name,
        "answerable_questions": answerable_total,
        "hits_at_3": answerable_hits,
        "hit_at_3": round(hit_rate, 4),
        "answer_matches": answer_matches,
        "answer_match_rate": round(answer_match_rate, 4),
        "unanswerable_questions": unanswerable_total,
        "correct_abstentions": unanswerable_correct,
        "correct_abstention_rate": round(abstention_rate, 4),
    }

    print("\nConfiguration summary:", summary)

    return rows, summary


def main():
    print("=" * 65)
    print("ASSESSMENT 4 - TASK 4 CONFIGURATION EVALUATION")
    print("=" * 65)

    questions = load_dataset()
    chunks = load_chunks()

    print("Golden questions:", len(questions))
    print("Answerable:", sum(q["answerable"] for q in questions))
    print("Unanswerable:", sum(not q["answerable"] for q in questions))
    print("Indexed chunks:", len(chunks))

    print("\nInitializing local search models...")
    engine = HybridSearch()

    all_rows = []
    summaries = []

    for config in ["Vector", "Hybrid_Reranking"]:
        rows, summary = evaluate_configuration(engine, questions, chunks, config)

        all_rows.extend(rows)
        summaries.append(summary)

    csv_path = RESULTS_DIR / "configuration_results.csv"

    with open(csv_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=all_rows[0].keys())
        writer.writeheader()
        writer.writerows(all_rows)

    summary_path = RESULTS_DIR / "configuration_summary.json"

    with open(summary_path, "w", encoding="utf-8") as file:
        json.dump(summaries, file, indent=4)

    print("\n" + "=" * 65)
    print("FINAL COMPARISON")
    print("=" * 65)

    for summary in summaries:
        print(
            f"{summary['configuration']}: "
            f"Hit@3 = {summary['hits_at_3']}/"
            f"{summary['answerable_questions']} "
            f"({summary['hit_at_3']:.1%}), "
            f"Answer matches = {summary['answer_matches']}/"
            f"{summary['answerable_questions']} "
            f"({summary['answer_match_rate']:.1%}), "
            f"Correct abstention = "
            f"{summary['correct_abstentions']}/"
            f"{summary['unanswerable_questions']} "
            f"({summary['correct_abstention_rate']:.1%})"
        )

    print("\nSaved:", csv_path)
    print("Saved:", summary_path)

    print(
        "\nNOTE: Answer matching uses token-overlap F1 "
        "with a threshold of 0.80. "
        "This is an automatic lexical evaluation, "
        "not a human semantic assessment."
    )


if __name__ == "__main__":
    main()
