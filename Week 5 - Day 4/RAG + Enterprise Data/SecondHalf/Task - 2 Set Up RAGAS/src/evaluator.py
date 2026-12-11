import os
import json
import logging
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from datasets import Dataset

from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings

from ragas import evaluate
from ragas.run_config import RunConfig
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper

from ragas.metrics import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

INPUT_PATH = PROJECT_ROOT / "data" / "evaluation_results.jsonl"
RESULTS_DIR = PROJECT_ROOT / "results"
SCORES_PATH = RESULTS_DIR / "ragas_scores.csv"
SUMMARY_PATH = RESULTS_DIR / "summary.json"
ERROR_LOG_PATH = RESULTS_DIR / "ragas_errors.log"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(ERROR_LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
    force=True,
)

logger = logging.getLogger("ragas_evaluation")


def create_metrics():
    """Configure Groq judge LLM, Hugging Face embeddings and metrics."""

    api_key = os.getenv("GROQ_JUDGE_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise RuntimeError("GROQ_JUDGE_API_KEY or GROQ_MODEL missing from .env")

    chat_model = ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        temperature=0,
        max_tokens=1200,
        n=1,
        max_retries=0,
    )

    judge_llm = LangchainLLMWrapper(chat_model)

    hf_embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    embeddings = LangchainEmbeddingsWrapper(hf_embeddings)

    metrics = [
        Faithfulness(llm=judge_llm, max_retries=0),
        AnswerRelevancy(llm=judge_llm, embeddings=embeddings, strictness=1),
        ContextPrecision(llm=judge_llm, max_retries=0),
        ContextRecall(llm=judge_llm, max_retries=0),
    ]

    return metrics


def load_results():
    """Load generated question-answer-context records."""

    with INPUT_PATH.open(encoding="utf-8-sig") as file:
        return [json.loads(line) for line in file if line.strip()]


def run_evaluation(limit=1, start=0):
    """Evaluate selected records using RAGAS."""

    records = load_results()
    records = records[start:]

    if limit is not None:
        records = records[:limit]

    if not records:
        raise ValueError("No evaluation records found.")

    dataset = Dataset.from_list(
        [
            {
                "user_input": item["question"],
                "response": item["answer"],
                "retrieved_contexts": item["contexts"],
                "reference": item["ground_truth"],
            }
            for item in records
        ]
    )

    print(f"Evaluating {len(records)} questions...")

    metrics = create_metrics()

    result = evaluate(
        dataset=dataset,
        metrics=metrics,
        raise_exceptions=False,
        show_progress=True,
        batch_size=1,
        run_config=RunConfig(max_workers=1, max_retries=0),
    )

    df = result.to_pandas()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    question_scores_path = RESULTS_DIR / f"ragas_scores_q{start + 1}.csv"
    question_summary_path = RESULTS_DIR / f"summary_q{start + 1}.json"

    df.to_csv(question_scores_path, index=False, encoding="utf-8")

    metric_names = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall",
    ]

    summary = {}

    print("\nINDIVIDUAL QUESTION SCORES")

    for index, row in df.iterrows():
        print(f"\nQuestion {start + index + 1}: {row.get('user_input', '')}")

        for metric in metric_names:
            print(f"{metric}: {row.get(metric)}")

    print("\nAVERAGE SCORES")

    for metric in metric_names:
        if metric in df.columns:
            average = pd.to_numeric(
                df[metric],
                errors="coerce",
            ).mean()

            summary[metric] = float(average) if pd.notna(average) else None

            print(f"{metric}: {summary[metric]}")

    with question_summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print(f"\nDetailed scores saved to: {question_scores_path}")
    print(f"Summary saved to: {question_summary_path}")

    return df, summary


if __name__ == "__main__":
    run_evaluation(limit=5)
