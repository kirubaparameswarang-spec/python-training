import os
import json
import asyncio
import argparse
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from ragas.dataset_schema import SingleTurnSample
from ragas.llms import llm_factory
from ragas.embeddings import HuggingFaceEmbeddings
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)


ROOT = Path(__file__).resolve().parents[1]

METRIC_NAMES = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
]

METRIC_DELAY = 3
MAX_RETRIES = 3
RETRY_DELAY = 10


def load_records(path):
    with path.open(encoding="utf-8-sig") as file:
        return [json.loads(line) for line in file if line.strip()]


def create_metrics():

    load_dotenv(ROOT / ".env")

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("RAGAS_JUDGE_MODEL") or os.getenv("GROQ_MODEL")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing.")

    if not model:
        raise RuntimeError("RAGAS_JUDGE_MODEL or GROQ_MODEL is missing.")

    print("Using Groq model:", model)

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    judge_llm = llm_factory(
        model=model,
        provider="openai",
        client=client,
        temperature=0.0,
        max_tokens=2048,
    )

    embeddings = HuggingFaceEmbeddings(model="sentence-transformers/all-MiniLM-L6-v2")

    return [
        Faithfulness(llm=judge_llm),
        AnswerRelevancy(llm=judge_llm, embeddings=embeddings),
        ContextPrecision(llm=judge_llm),
        ContextRecall(llm=judge_llm),
    ]


async def score_one(metric, sample):

    name = metric.name

    metric_inputs = {
        "faithfulness": {
            "user_input": sample.user_input,
            "response": sample.response,
            "retrieved_contexts": sample.retrieved_contexts,
        },
        "answer_relevancy": {
            "user_input": sample.user_input,
            "response": sample.response,
        },
        "context_precision": {
            "user_input": sample.user_input,
            "reference": sample.reference,
            "retrieved_contexts": sample.retrieved_contexts,
        },
        "context_recall": {
            "user_input": sample.user_input,
            "retrieved_contexts": sample.retrieved_contexts,
            "reference": sample.reference,
        },
    }

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            result = await metric.ascore(**metric_inputs[name])

            return float(result.value)

        except Exception as error:

            print(
                f"    {name} attempt {attempt} failed: "
                f"{type(error).__name__}: {error}"
            )

            if attempt < MAX_RETRIES:
                await asyncio.sleep(RETRY_DELAY)

    return None


def load_or_create_scores(records, output_path, resume):

    questions = [item["question"] for item in records]

    if resume and output_path.exists():

        scores = pd.read_csv(output_path)

        if scores["question"].tolist() != questions:
            raise ValueError("Existing score questions do not match input.")

        print("Resume mode: existing scores preserved.")

    else:

        scores = pd.DataFrame({"question": questions})

    for name in METRIC_NAMES:

        if name not in scores.columns:
            scores[name] = float("nan")

    return scores[["question"] + METRIC_NAMES]


async def run_scoring(records, metrics, scores, output_path, limit=1, start=1):

    processed = 0

    for index, item in enumerate(records):

        # Skip questions before the requested start.
        if index + 1 < start:
            continue

        # Stop after the requested number.
        if limit > 0 and processed >= limit:
            break

        missing = [name for name in METRIC_NAMES if pd.isna(scores.loc[index, name])]

        if not missing:

            print(f"\nQuestion {index + 1}: " "already scored. Skipping.")

            continue

        print(f"\nQuestion {index + 1}/{len(records)}: " f"{item['question']}")

        sample = SingleTurnSample(
            user_input=item["question"],
            response=item["answer"],
            retrieved_contexts=item.get("contexts", []),
            reference=item["ground_truth"],
        )

        for metric in metrics:

            name = metric.name

            if name not in missing:
                continue

            print(f"\n  Scoring {name}...")

            score = await score_one(metric, sample)

            scores.loc[index, name] = score

            print(f"  {name}: {score}")

            # Save after each metric.
            scores.to_csv(output_path, index=False)

            await asyncio.sleep(METRIC_DELAY)

        processed += 1

        # Save after every question.
        scores.to_csv(output_path, index=False)

    print(f"\nQuestions processed this run: {processed}")

    return scores


def main():

    parser = argparse.ArgumentParser(description="Groq-based RAGAS evaluator")

    parser.add_argument("--input", required=True)

    parser.add_argument("--output", required=True)

    parser.add_argument("--resume", action="store_true")

    parser.add_argument("--limit", type=int, default=1)

    parser.add_argument("--start", type=int, default=1)

    args = parser.parse_args()

    if args.limit < 0 or args.start < 1:
        parser.error("--limit must be >= 0 and --start must be >= 1")

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.is_absolute():
        input_path = ROOT / input_path

    if not output_path.is_absolute():
        output_path = ROOT / output_path

    records = load_records(input_path)

    if not records:
        raise ValueError("No experiment results found.")

    if args.start > len(records):
        raise ValueError("Start question exceeds available questions.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    scores = load_or_create_scores(records, output_path, args.resume)

    print("\n========== RAGAS EVALUATION ==========")

    print("Questions:", len(records))
    print("Starting question:", args.start)
    print("Question limit:", args.limit)

    print("Missing metric scores:", int(scores[METRIC_NAMES].isna().sum().sum()))

    metrics = create_metrics()

    scores = asyncio.run(
        run_scoring(records, metrics, scores, output_path, args.limit, args.start)
    )

    averages = scores[METRIC_NAMES].mean()

    average_path = output_path.with_name(output_path.stem + "_averages.csv")

    averages.to_csv(average_path, header=["average_score"])

    print("\n========== RAGAS AVERAGES ==========")

    for name, value in averages.items():

        if pd.notna(value):
            print(f"{name}: {value:.4f}")
        else:
            print(f"{name}: No valid scores")

    print("\nSaved scores:", output_path)
    print("Saved averages:", average_path)


if __name__ == "__main__":
    main()
