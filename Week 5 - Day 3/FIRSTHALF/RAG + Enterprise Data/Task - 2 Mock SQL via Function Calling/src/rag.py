import os
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from groq import Groq

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TASK1_CHROMA_DIR = PROJECT_ROOT.parent / "Task - 1 Multi-Source Ingestion" / "chroma_db"

load_dotenv(PROJECT_ROOT / ".env")

client = chromadb.PersistentClient(path=str(TASK1_CHROMA_DIR))
collection = client.get_collection("enterprise_documents")

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def extract_printed_page(text: str):
    """Extract the printed page number from OCR text."""
    match = re.search(
        r"Page\s*No\.?\s*[-:]\s*Page\s*(\d+)\s+of\s+\d+",
        text,
        re.IGNORECASE,
    )
    return match.group(1) if match else None


def retrieve_policy(question: str, top_k: int = 3):
    """Retrieve and rerank relevant chunks from the HR policy manual."""
    results = collection.query(
        query_texts=[f"{question} Leave Policy Casual Leave Earned Leave HR/LP/04"],
        n_results=15,
        where={
            "$and": [
                {"source_type": {"$eq": "pdf_ocr"}},
                {"source_file": {"$eq": "hr_policy.txt"}},
            ]
        },
        include=["documents", "metadatas", "distances"],
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    chunks = []

    keyword_weights = {
        "casual leave": 3,
        "earned leave": 3,
        "maternity leave": 3,
        "leave approval": 3,
        "leave regulations": 2,
        "leave policy": 1,
    }

    for document, metadata, distance in zip(documents, metadatas, distances):
        text = document.lower()

        relevance_score = sum(
            weight for keyword, weight in keyword_weights.items() if keyword in text
        )

        chunks.append(
            {
                "text": document,
                "metadata": metadata,
                "distance": distance,
                "relevance_score": relevance_score,
            }
        )

    chunks.sort(
        key=lambda item: (
            -item["relevance_score"],
            item["distance"],
        )
    )

    selected_chunks = chunks[:top_k]

    # Include the next chunk to preserve sentences split across chunks.
    expanded_chunks = []
    seen_chunks = set()

    for item in selected_chunks:
        chunk_number = item["metadata"].get("chunk")

        if chunk_number in seen_chunks:
            continue

        expanded_chunks.append(item)
        seen_chunks.add(chunk_number)

        if isinstance(chunk_number, int):
            next_result = collection.get(
                where={
                    "$and": [
                        {"source_type": {"$eq": "pdf_ocr"}},
                        {"source_file": {"$eq": "hr_policy.txt"}},
                        {"chunk": {"$eq": chunk_number + 1}},
                    ]
                },
                include=["documents", "metadatas"],
            )

            for document, metadata in zip(
                next_result["documents"],
                next_result["metadatas"],
            ):
                next_number = metadata.get("chunk")

                if next_number not in seen_chunks:
                    expanded_chunks.append(
                        {
                            "text": document,
                            "metadata": metadata,
                            "distance": item["distance"],
                            "relevance_score": 0,
                        }
                    )
                    seen_chunks.add(next_number)

    return expanded_chunks


def answer_policy(question: str):
    """Answer a policy question using retrieved context only."""
    chunks = retrieve_policy(question)

    if not chunks:
        return {
            "answer": "I don't know. No relevant policy context was found.",
            "sources": [],
            "retrieved_chunks": 0,
        }

    context_parts = []
    sources = []

    for chunk in chunks:
        metadata = chunk["metadata"]
        source = metadata.get("source_file", metadata.get("source", "Unknown source"))
        page = metadata.get("page", 0)

        if metadata.get("source_type") == "pdf_ocr":
            printed_page = extract_printed_page(chunk["text"])

            if printed_page:
                citation = f"{source} (OCR; printed page {printed_page})"
            else:
                citation = f"{source} (OCR; printed page unavailable)"
        else:
            citation = f"{source}, page {page}"

        context_parts.append(f"[Source: {citation}]\n{chunk['text']}")

        if citation not in sources:
            sources.append(citation)

    context = "\n\n".join(context_parts)

    response = groq_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an HR policy assistant. Answer ONLY using "
                    "the supplied context. Do not use outside knowledge "
                    "or invent policy details. If the context does not "
                    "contain enough information, respond exactly with "
                    "'I don't know.' Cite the relevant source and page "
                    "when answering."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {question}\n\n" f"Retrieved policy context:\n{context}"
                ),
            },
        ],
        temperature=0,
    )

    return {
        "answer": response.choices[0].message.content,
        "sources": sources,
        "retrieved_chunks": len(chunks),
    }


if __name__ == "__main__":
    question = "What is the HR policy about employee leave?"
    result = answer_policy(question)

    print("Question:", question)
    print("Answer:", result["answer"])
    print("Sources:")
    for source in result["sources"]:
        print("-", source)
    print("Retrieved chunks:", result["retrieved_chunks"])
