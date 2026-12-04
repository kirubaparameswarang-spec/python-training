import time
from pathlib import Path

import chromadb

from hasher import file_hash
from registry import load_registry, update_registry
from processor import process_file


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"

client = chromadb.PersistentClient(path=str(CHROMA_DIR))

collection = client.get_or_create_collection(
    name="enterprise_documents", metadata={"hnsw:space": "cosine"}
)


def source_type(path):
    """Identify the source category."""
    if path.suffix.lower() == ".csv":
        return "csv"
    if path.suffix.lower() == ".txt":
        return "pdf_ocr"
    return "pdf"


def ingest_file(path, registry):
    """Index a new or changed file and skip unchanged files."""
    path = Path(path)
    relative_path = str(path.relative_to(PROJECT_ROOT))
    current_hash = file_hash(path)

    old_record = registry.get(relative_path)

    if old_record and old_record.get("hash") == current_hash:
        print(f"{path.name:<22} unchanged -> skipped")
        return "skipped", 0

    status = "changed" if old_record else "new"

    chunks = process_file(path)

    # Remove previous chunks when a file has changed.
    if old_record:
        collection.delete(where={"source_key": relative_path})

    if chunks:
        documents = []
        metadatas = []
        ids = []

        for index, chunk in enumerate(chunks):
            metadata = dict(chunk["metadata"])
            metadata["source_key"] = relative_path

            documents.append(chunk["text"])
            metadatas.append(metadata)
            ids.append(f"{relative_path}__{index}")

        collection.add(ids=ids, documents=documents, metadatas=metadatas)

    update_registry(path, current_hash, len(chunks), source_type(path))

    action = "re-indexed" if status == "changed" else "indexed"

    print(f"{path.name:<22} {status:<8} -> " f"{action} ({len(chunks)} chunks)")

    return status, len(chunks)


def ingest_all():
    """Ingest all PDF, OCR text, and CSV sources."""
    start_time = time.perf_counter()

    registry = load_registry()

    supported = {".pdf", ".txt", ".csv"}

    files = sorted(
        path
        for path in DATA_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in supported
    )

    summary = {
        "pdf": {"files": 0, "chunks": 0},
        "pdf_ocr": {"files": 0, "chunks": 0},
        "csv": {"files": 0, "chunks": 0},
        "skipped": 0,
        "new": 0,
        "changed": 0,
    }

    for path in files:
        category = source_type(path)

        status, chunk_count = ingest_file(path, registry)

        if status == "skipped":
            summary["skipped"] += 1
        else:
            summary[status] += 1
            summary[category]["files"] += 1
            summary[category]["chunks"] += chunk_count

    elapsed = time.perf_counter() - start_time

    print("\n========== INGESTION SUMMARY ==========")
    print(f"PDF files:       {summary['pdf']['files']}")
    print(f"PDF chunks:      {summary['pdf']['chunks']}")
    print(f"OCR files:       {summary['pdf_ocr']['files']}")
    print(f"OCR chunks:      {summary['pdf_ocr']['chunks']}")
    print(f"CSV files:       {summary['csv']['files']}")
    print(f"CSV chunks:      {summary['csv']['chunks']}")
    print(f"New files:       {summary['new']}")
    print(f"Changed files:   {summary['changed']}")
    print(f"Skipped files:   {summary['skipped']}")
    print(f"Total chunks:    {collection.count()}")
    print(f"Time taken:      {elapsed:.2f} seconds")
    print("=======================================")


if __name__ == "__main__":
    ingest_all()
