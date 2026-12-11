import os
import re
import csv
import json
import sqlite3
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

CHROMA_PATH = (
    r"C:\Users\Admin\Desktop\PYTHONTRAIN\Week 5 - Day 3"
    r"\FIRSTHALF\RAG + Enterprise Data"
    r"\Task - 1 Multi-Source Ingestion\chroma_db"
)

DATA_ROOT = (
    Path(r"C:\Users\Admin\Desktop\PYTHONTRAIN\Week 5 - Day 3")
    / "FIRSTHALF"
    / "RAG + Enterprise Data"
)

CSV_ROOT = DATA_ROOT / "Task - 1 Multi-Source Ingestion" / "data" / "csv"

DB_PATH = DATA_ROOT / "Task - 2 Mock SQL via Function Calling" / "data" / "mock_hr.db"

GOLDEN_PATH = PROJECT_ROOT / "data" / "golden_30.jsonl"
RESULTS_PATH = PROJECT_ROOT / "data" / "evaluation_results.jsonl"

chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma_client.get_collection("enterprise_documents")


def load_golden_dataset():
    """Load the golden dataset, including UTF-8 BOM support."""
    with GOLDEN_PATH.open(encoding="utf-8-sig") as file:
        return [json.loads(line) for line in file if line.strip()]


def retrieve_pdf(question, source, top_k=4):
    """Retrieve PDF chunks from the specified source only."""
    result = collection.query(
        query_texts=[question],
        n_results=top_k,
        where={"source": source},
        include=["documents", "metadatas"],
    )

    contexts = []

    for document, metadata in zip(
        result["documents"][0],
        result["metadatas"][0],
    ):
        page = metadata.get("page", "Unknown")
        contexts.append(f"Source: {source}, Page: {page}\n{document}")

    return contexts


def retrieve_csv(question, source):
    """Retrieve the exact CSV row identified by the question."""
    csv_path = CSV_ROOT / source

    if source == "employees.csv":
        match = re.search(r"employee\s+(\d+)", question, re.IGNORECASE)
        key_column = "employee_id"
    else:
        match = re.search(r"\b(L\d+)\b", question, re.IGNORECASE)
        key_column = "leave_id"

    if not match:
        return []

    record_id = match.group(1)

    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)

        for row in rows:
            if row[key_column] == record_id:
                row_text = " | ".join(f"{key}: {value}" for key, value in row.items())
                return [f"Source: {source}\n{row_text}"]

    return []


def retrieve_sql(question, source):
    """Retrieve the relevant SQL record using parameterized queries."""
    connection = sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True,
    )

    try:
        match = re.search(
            r"employee\s+(\d+)",
            question,
            re.IGNORECASE,
        )

        if not match:
            return []

        employee_id = int(match.group(1))
        contexts = []

        if source.endswith(":employees"):
            row = connection.execute(
                """
                SELECT emp_id, name, department, designation
                FROM employees
                WHERE emp_id = ?
                """,
                (employee_id,),
            ).fetchone()

            if row:
                contexts.append(
                    "SQL employees record: "
                    f"Employee ID: {row[0]}, Name: {row[1]}, "
                    f"Department: {row[2]}, Designation: {row[3]}"
                )

        elif source.endswith(":leaves"):
            row = connection.execute(
                """
                SELECT emp_id, leave_type, total_days, used_days
                FROM leaves
                WHERE emp_id = ? AND leave_type = 'Annual'
                """,
                (employee_id,),
            ).fetchone()

            if row:
                remaining = row[2] - row[3]
                contexts.append(
                    "SQL leaves record: "
                    f"Employee ID: {row[0]}, Leave type: {row[1]}, "
                    f"Total days: {row[2]}, Used days: {row[3]}, "
                    f"Remaining days: {remaining}"
                )

        elif source.endswith(":payslips"):
            row = connection.execute(
                """
                SELECT emp_id, month, gross_salary,
                       deductions, net_salary
                FROM payslips
                WHERE emp_id = ? AND month = ?
                """,
                (employee_id, "2026-11"),
            ).fetchone()

            if row:
                contexts.append(
                    "SQL payslip record: "
                    f"Employee ID: {row[0]}, Month: {row[1]}, "
                    f"Gross salary: {row[2]}, "
                    f"Deductions: {row[3]}, Net salary: {row[4]}"
                )

        return contexts

    finally:
        connection.close()


def retrieve_contexts(question, source):
    """Route a question to its correct source."""
    if source.endswith(".pdf"):
        return retrieve_pdf(question, source)

    if source.endswith(".csv"):
        return retrieve_csv(question, source)

    if source.startswith("mock_hr.db:"):
        return retrieve_sql(question, source)

    raise ValueError(f"Unsupported source: {source}")


def generate_answer(question, contexts):
    """Generate an answer using only retrieved evidence."""
    if not contexts:
        return "I don't know"

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise RuntimeError("Groq configuration is missing from .env")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    context_text = "\n\n".join(contexts)

    response = client.chat.completions.create(
        model=model,
        temperature=0,
        max_tokens=600,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an enterprise RAG assistant. "
                    "Answer ONLY using the supplied evidence. "
                    "Never use outside knowledge or invent facts. "
                    "If the evidence does not contain the answer, "
                    "respond exactly: I don't know. "
                    "Include every relevant requirement, approval, condition, and step stated in the evidence. Do not omit important details. Answer in a complete, direct sentence that explicitly addresses the question. Keep answers concise and factual."
                ),
            },
            {
                "role": "user",
                "content": (f"Evidence:\n{context_text}\n\n" f"Question: {question}"),
            },
        ],
    )

    answer = response.choices[0].message.content.strip()

    if "i don't know" in answer.lower():
        return "I don't know"

    return answer


def run_pipeline_for_dataset(records=None, limit=None):
    """
    Run retrieval and generation for each golden question.

    Returns records containing question, answer, contexts,
    and ground_truth.
    """
    if records is None:
        records = load_golden_dataset()

    if limit is not None:
        records = records[:limit]

    results = []

    for index, item in enumerate(records, start=1):
        question = item["question"]
        source = item["source"]

        print(f"\nProcessing {index}/{len(records)}: {question}")

        contexts = retrieve_contexts(question, source)
        answer = generate_answer(question, contexts)

        result = {
            "question": question,
            "answer": answer,
            "contexts": contexts,
            "ground_truth": item["ground_truth"],
        }

        results.append(result)

        print("Retrieved contexts:", len(contexts))
        print("Answer:", answer)

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        for result in results:
            file.write(json.dumps(result, ensure_ascii=False) + "\n")

    print(f"\nSaved {len(results)} results to {RESULTS_PATH}")

    return results
