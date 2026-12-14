import json
import time
import argparse

from config import GOLDEN_DATASET, RESULTS_DIR, VARIANTS
from retrieval import PDFRetrievalEngine
from structured_retrieval import retrieve_structured
from generator import generate_answer


def load_golden_dataset():
    with GOLDEN_DATASET.open(encoding="utf-8-sig") as file:
        return [json.loads(line) for line in file if line.strip()]


def load_completed(output_path):
    completed = {}

    if output_path.exists():
        with output_path.open(encoding="utf-8-sig") as file:
            for line in file:
                if line.strip():
                    item = json.loads(line)
                    completed[item["question"]] = item

    return completed


def save_record(output_path, record):
    with output_path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def run_variant(variant_id, questions, test_mode=False):
    suffix = "_test" if test_mode else ""
    output_path = RESULTS_DIR / f"variant_{variant_id}{suffix}.jsonl"
    completed = load_completed(output_path)

    print("\n" + "=" * 75)
    print(f"VARIANT {variant_id}: {VARIANTS[variant_id]['name']}")
    print("=" * 75)

    engine = PDFRetrievalEngine(variant_id)

    print("\nBuilding PDF index...")
    build_info = engine.build()
    print("Chunks:", build_info["chunks"])
    print("Sources:", build_info["sources"])

    setup_start = time.perf_counter()

    if VARIANTS[variant_id]["rerank"]:
        from sentence_transformers import CrossEncoder
        from config import RERANKER_MODEL

        print("Loading reranker before question timing...")
        engine.reranker = CrossEncoder(RERANKER_MODEL)

    setup_seconds = time.perf_counter() - setup_start
    print("Additional model setup seconds:", round(setup_seconds, 2))

    total_latency = 0.0
    total_prompt_tokens = 0
    total_completion_tokens = 0
    processed_this_run = 0

    for index, item in enumerate(questions, start=1):
        question = item["question"]

        if question in completed:
            print(f"\n[{index}/30] Already completed - skipping")
            continue

        source = item["source"]

        print(f"\n[{index}/30] {question}")
        print("Source:", source)

        start_time = time.perf_counter()

        retrieval_start = time.perf_counter()

        if source.lower().endswith(".pdf"):
            retrieved = engine.retrieve(question, source)

            contexts = [result["text"] for result in retrieved]

            retrieval_metadata = [result["metadata"] for result in retrieved]

        else:
            structured_context = retrieve_structured(
                question,
                source,
            )

            contexts = [structured_context] if structured_context else []

            retrieval_metadata = (
                [{"source": source, "type": "structured"}] if structured_context else []
            )

        retrieval_seconds = time.perf_counter() - retrieval_start

        generation = generate_answer(question, contexts)

        latency_seconds = time.perf_counter() - start_time

        record = {
            "variant": variant_id,
            "question": question,
            "source": source,
            "ground_truth": item["ground_truth"],
            "answer": generation["answer"],
            "contexts": contexts,
            "retrieval_metadata": retrieval_metadata,
            "retrieval_seconds": round(retrieval_seconds, 4),
            "latency_seconds": round(latency_seconds, 4),
            "prompt_tokens": generation["prompt_tokens"],
            "completion_tokens": generation["completion_tokens"],
            "total_tokens": generation["total_tokens"],
            "model": generation["model"],
        }

        save_record(output_path, record)
        completed[question] = record

        total_latency += latency_seconds
        total_prompt_tokens += generation["prompt_tokens"]
        total_completion_tokens += generation["completion_tokens"]
        processed_this_run += 1

        print("Answer:", generation["answer"])
        print("Latency:", round(latency_seconds, 2), "seconds")
        print("Tokens:", generation["total_tokens"])

    records = list(completed.values())

    summary = {
        "variant": variant_id,
        "name": VARIANTS[variant_id]["name"],
        "questions_completed": len(records),
        "questions_processed_this_run": processed_this_run,
        "additional_model_setup_seconds": round(setup_seconds, 4),
        "total_latency_seconds": round(sum(r["latency_seconds"] for r in records), 4),
        "average_latency_seconds": (
            round(sum(r["latency_seconds"] for r in records) / len(records), 4)
            if records
            else 0
        ),
        "prompt_tokens": sum(r["prompt_tokens"] for r in records),
        "completion_tokens": sum(r["completion_tokens"] for r in records),
        "total_tokens": sum(r["total_tokens"] for r in records),
        "results_file": str(output_path),
    }

    summary_path = RESULTS_DIR / f"variant_{variant_id}{suffix}_summary.json"

    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\nVARIANT SUMMARY")
    print(json.dumps(summary, indent=4))


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    questions = load_golden_dataset()

    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    if len(questions) != 30:
        raise ValueError(f"Expected 30 golden questions, found {len(questions)}")

    if args.limit is not None:
        if args.limit < 1 or args.limit > 30:
            raise ValueError("--limit must be between 1 and 30")
        questions = questions[: args.limit]

    print("Golden questions in this run:", len(questions))
    print("Variants:", ", ".join(VARIANTS))

    for variant_id in ["A", "B", "C"]:
        run_variant(variant_id, questions, test_mode=args.limit is not None)

    print("\nAll three experiment variants have finished.")


if __name__ == "__main__":
    main()
