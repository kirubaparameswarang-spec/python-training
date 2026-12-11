import os
import json
import argparse
import asyncio
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from ragas.llms import llm_factory
from ragas.embeddings import HuggingFaceEmbeddings

from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = PROJECT_ROOT / "data" / "evaluation_results.jsonl"
OUTPUT_DIR = PROJECT_ROOT / "results"
SCORES_PATH = OUTPUT_DIR / "ragas_scores.csv"

MAX_RETRIES = 1
RETRY_DELAY = 5
METRIC_DELAY = 2

METRIC_NAMES = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
]


def load_results(limit=None):
    with RESULTS_PATH.open(encoding="utf-8-sig") as file:
        records = [json.loads(line) for line in file if line.strip()]

    if limit is not None:
        records = records[:limit]

    return records


def create_metrics():
    load_dotenv(PROJECT_ROOT / ".env")

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise RuntimeError("Groq configuration is missing from .env")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    judge_llm = llm_factory(
        model=model,
        provider="openai",
        client=client,
        temperature=0.6,
        top_p=0.95,
        max_tokens=None,
        max_completion_tokens=512,
        extra_body={
            "reasoning_effort": "low",
            "include_reasoning": False,
        },
    )

    embeddings = HuggingFaceEmbeddings(model="sentence-transformers/all-MiniLM-L6-v2")

    return [
        Faithfulness(llm=judge_llm),
        AnswerRelevancy(llm=judge_llm, embeddings=embeddings),
        ContextPrecision(llm=judge_llm),
        ContextRecall(llm=judge_llm),
    ]


def load_existing_scores(records):
    if not SCORES_PATH.exists():
        return pd.DataFrame({"question": [r["question"] for r in records]})

    existing = pd.read_csv(SCORES_PATH)

    if len(existing) != len(records):
        raise ValueError("Existing score file does not match the dataset length.")

    if existing["question"].tolist() != [r["question"] for r in records]:
        raise ValueError("Existing score questions do not match the pipeline dataset.")

    return existing


async def score_metric(metric, metric_inputs):
    try:
        result = await metric.ascore(**metric_inputs)
        return float(result.value)

    except Exception as error:
        print(f"  Warning: {metric.name}: {error}")
        return None


async def score_question(item, metrics, existing_row):
    question = item["question"]
    answer = item["answer"]
    contexts = item["contexts"]
    reference = item["ground_truth"]

    inputs = [
        {
            "user_input": question,
            "response": answer,
            "retrieved_contexts": contexts,
        },
        {
            "user_input": question,
            "response": answer,
        },
        {
            "user_input": question,
            "reference": reference,
            "retrieved_contexts": contexts,
        },
        {
            "user_input": question,
            "retrieved_contexts": contexts,
            "reference": reference,
        },
    ]

    row = existing_row.copy()
    row["question"] = question

    for metric, metric_inputs in zip(metrics, inputs):
        metric_name = metric.name

        current_value = row.get(metric_name)

        if pd.notna(current_value):
            print(f"  {metric_name}: already scored, skipping")
            continue

        print(f"  Scoring {metric_name}...")

        score = await score_metric(metric, metric_inputs)
        row[metric_name] = score

        print(f"  {metric_name}: {score}")

        await asyncio.sleep(METRIC_DELAY)

    return row


async def run_scoring(records, metrics, scores_df):
    for index, item in enumerate(records):
        existing_row = scores_df.iloc[index].to_dict()

        missing = [name for name in METRIC_NAMES if pd.isna(existing_row.get(name))]

        if not missing:
            print(f"\nQuestion {index + 1}: fully scored, skipping")
            continue

        print(f"\nQuestion {index + 1}/{len(records)}: " f"{item['question']}")

        updated_row = await score_question(
            item,
            metrics,
            existing_row,
        )

        for metric_name in METRIC_NAMES:
            scores_df.loc[index, metric_name] = updated_row.get(metric_name)

        # Save after every question to protect completed work.
        scores_df.to_csv(SCORES_PATH, index=False)

    return scores_df


def save_averages(scores_df):
    averages = scores_df[METRIC_NAMES].mean()

    averages.to_csv(
        OUTPUT_DIR / "ragas_average_scores.csv",
        header=["average_score"],
    )

    print("\n========== AVERAGE METRICS ==========")

    for metric, score in averages.items():
        if pd.notna(score):
            print(f"{metric}: {score:.4f}")
        else:
            print(f"{metric}: No valid scores")


def run_evaluation(limit=None, resume=False):
    records = load_results(limit)

    if not records:
        raise ValueError("No pipeline results found.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if resume:
        scores_df = load_existing_scores(records)
        print("Resume mode: existing scores will be preserved.")
    else:
        scores_df = pd.DataFrame({"question": [r["question"] for r in records]})

    for metric_name in METRIC_NAMES:
        if metric_name not in scores_df.columns:
            scores_df[metric_name] = float("nan")

    scores_df = scores_df[["question"] + METRIC_NAMES]

    print(f"Dataset questions: {len(records)}")
    print(
        "Missing metric values:",
        int(scores_df[METRIC_NAMES].isna().sum().sum()),
    )

    metrics = create_metrics()

    scores_df = asyncio.run(run_scoring(records, metrics, scores_df))

    scores_df.to_csv(SCORES_PATH, index=False)

    print("\n========== INDIVIDUAL SCORES ==========")
    print(scores_df.to_string(index=False))

    save_averages(scores_df)

    print("\nSaved:")
    print("results/ragas_scores.csv")
    print("results/ragas_average_scores.csv")

    return scores_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Evaluate only the first N questions.",
    )

    parser.add_argument(
        "--resume",
        action="store_true",
        help="Continue scoring only missing metric values.",
    )

    args = parser.parse_args()

    run_evaluation(
        limit=args.limit,
        resume=args.resume,
    )
