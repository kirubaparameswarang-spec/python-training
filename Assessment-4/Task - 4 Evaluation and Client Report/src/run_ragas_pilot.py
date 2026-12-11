import asyncio
import csv
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI
from instructor import Mode

from ragas.cache import DiskCacheBackend
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecisionWithReference,
    ContextRecall,
)


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

ASSESSMENT_ROOT = ROOT.parent
WORKSPACE_ROOT = ROOT.parent.parent

CSV_PATH = ROOT / "results" / "configuration_results.csv"

CHUNKS_PATH = (
    ASSESSMENT_ROOT / "Task - 1 Multi-Format Ingestion" / "data" / "indexed_chunks.json"
)

ENV_PATH = WORKSPACE_ROOT / "Assessment 3" / ".env"

CACHE_PATH = ROOT / "results" / "ragas_cache"

# Separate output for Hybrid_Reranking
OUTPUT_PATH = ROOT / "results" / "ragas_pilot_q1_hybrid_reranking.json"

EXTERNAL_SITE = (
    WORKSPACE_ROOT
    / "Assessment 3"
    / "Task - 4 RAG Assistant API"
    / ".venv"
    / "Lib"
    / "site-packages"
)


# --------------------------------------------------
# 2. Load and validate local data
# --------------------------------------------------


def load_pilot_data():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(f"Indexed chunks not found: {CHUNKS_PATH}")

    with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    row = next(
        item
        for item in rows
        if item["question_id"] == "1" and item["configuration"] == "Hybrid_Reranking"
    )

    if row["answerable"].lower() != "true":
        raise ValueError("Pilot question must be answerable.")

    chunk_ids = [int(value.strip()) for value in row["retrieved_chunk_ids"].split(",")]

    chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))

    contexts = [chunks[index]["text"] for index in chunk_ids]

    return row, contexts


# --------------------------------------------------
# 3. Run the four RAGAS metrics
# --------------------------------------------------


async def main():
    if not ENV_PATH.exists():
        raise FileNotFoundError(f"Environment file not found: {ENV_PATH}")

    load_dotenv(ENV_PATH)

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise ValueError("Groq API key or model is missing.")

    # Load only Q1 for Hybrid_Reranking
    row, contexts = load_pilot_data()

    print(f"Pilot: Question 1 / {row['configuration']}")
    print("Retrieved chunks:", len(contexts))
    print("Cache directory:", CACHE_PATH)
    print("Only one question will be evaluated.")

    CACHE_PATH.mkdir(parents=True, exist_ok=True)

    cache = DiskCacheBackend(str(CACHE_PATH))

    client = AsyncOpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    llm = llm_factory(
        model,
        provider="openai",
        client=client,
        mode=Mode.MD_JSON,
        cache=cache,
        temperature=0,
    )

    # Verify external Python packages
    if not EXTERNAL_SITE.exists():
        raise FileNotFoundError(
            f"External package environment not found: {EXTERNAL_SITE}"
        )

    sys.path.insert(0, str(EXTERNAL_SITE))

    from ragas.embeddings import HuggingFaceEmbeddings

    # Use local embedding model
    embeddings = HuggingFaceEmbeddings(
        model="sentence-transformers/all-MiniLM-L6-v2",
        use_api=False,
    )

    # Initialize four RAGAS metrics
    metrics = {
        "faithfulness": Faithfulness(llm=llm),
        "answer_relevancy": AnswerRelevancy(
            llm=llm,
            embeddings=embeddings,
            strictness=1,
        ),
        "context_precision": ContextPrecisionWithReference(llm=llm),
        "context_recall": ContextRecall(llm=llm),
    }

    common = {
        "user_input": row["question"],
        "response": row["generated_answer"],
    }

    results = {}

    print("\nStarting Hybrid_Reranking pilot...")

    try:
        # Metric 1: Faithfulness
        results["faithfulness"] = (
            await metrics["faithfulness"].ascore(
                **common,
                retrieved_contexts=contexts,
            )
        ).value

        print("Faithfulness completed.")

        # Metric 2: Answer Relevancy
        results["answer_relevancy"] = (
            await metrics["answer_relevancy"].ascore(**common)
        ).value

        print("Answer Relevancy completed.")

        # Metric 3: Context Precision
        results["context_precision"] = (
            await metrics["context_precision"].ascore(
                user_input=row["question"],
                reference=row["expected_answer"],
                retrieved_contexts=contexts,
            )
        ).value

        print("Context Precision completed.")

        # Metric 4: Context Recall
        results["context_recall"] = (
            await metrics["context_recall"].ascore(
                user_input=row["question"],
                retrieved_contexts=contexts,
                reference=row["expected_answer"],
            )
        ).value

        print("Context Recall completed.")

        # Save results separately
        output = {
            "question_id": row["question_id"],
            "configuration": row["configuration"],
            "question": row["question"],
            "retrieved_chunk_ids": row["retrieved_chunk_ids"],
            "metrics": results,
        }

        OUTPUT_PATH.write_text(
            json.dumps(
                output,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        print("\nHybrid_Reranking pilot results:")
        print(
            json.dumps(
                output,
                indent=2,
                ensure_ascii=False,
            )
        )

        print("\nSaved to:", OUTPUT_PATH)

    finally:
        await client.close()


# --------------------------------------------------
# 4. Entry point
# --------------------------------------------------

if __name__ == "__main__":
    asyncio.run(main())
