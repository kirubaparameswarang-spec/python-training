import hashlib
import json
from pathlib import Path

from loader import load_document
from chunker import create_chunks


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MANIFEST_PATH = DATA_DIR / "ingestion_manifest.json"
CHUNKS_PATH = DATA_DIR / "indexed_chunks.json"


def calculate_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            sha256.update(block)

    return sha256.hexdigest()


def load_json(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    return {}


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def ingest_documents():
    manifest = load_json(MANIFEST_PATH)
    indexed_chunks = load_json(CHUNKS_PATH)

    changed_files = []
    skipped_files = []

    for file_path in sorted(DATA_DIR.iterdir()):
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in [
            ".pdf",
            ".docx",
            ".xlsx",
            ".xlsm",
            ".html",
            ".htm",
        ]:
            continue

        source = file_path.name
        file_hash = calculate_hash(file_path)

        if manifest.get(source) == file_hash:
            skipped_files.append(source)
            continue

        print(f"Processing changed file: {source}")

        documents = load_document(file_path)

        # Keep employee leave records restricted to HR.
        if source == "leave_records.xlsx":
            roles = ["hr"]
        else:
            roles = ["employee", "hr"]

        new_chunks = create_chunks(
            documents, chunk_size=512, overlap=50, allowed_roles=roles
        )

        # Remove old chunks for this source before replacing them.
        indexed_chunks = [
            chunk for chunk in indexed_chunks if chunk["metadata"]["source"] != source
        ]

        indexed_chunks.extend(new_chunks)
        manifest[source] = file_hash
        changed_files.append(source)

        print(f"  Extracted items: {len(documents)}")
        print(f"  Created chunks: {len(new_chunks)}")

    save_json(MANIFEST_PATH, manifest)
    save_json(CHUNKS_PATH, indexed_chunks)

    print("\nINGESTION SUMMARY")
    print("Changed files:", changed_files)
    print("Skipped unchanged files:", skipped_files)
    print("Total indexed chunks:", len(indexed_chunks))


if __name__ == "__main__":
    ingest_documents()
