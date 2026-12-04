import json
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = PROJECT_ROOT / "index_registry.json"


def load_registry():
    """Load the file indexing registry."""
    if not REGISTRY_PATH.exists():
        return {}

    with REGISTRY_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_registry(registry):
    """Save the file indexing registry."""
    with REGISTRY_PATH.open("w", encoding="utf-8") as file:
        json.dump(registry, file, indent=4)


def update_registry(path, file_hash, chunk_count, source_type):
    """Record the latest indexed version of a file."""
    path = Path(path)

    record = {
        "hash": file_hash,
        "file_name": path.name,
        "source_type": source_type,
        "chunks": chunk_count,
        "created_date": datetime.fromtimestamp(
            path.stat().st_ctime, timezone.utc
        ).isoformat(),
        "last_synced_at": datetime.now(timezone.utc).isoformat(),
    }

    registry = load_registry()
    registry[str(path.relative_to(PROJECT_ROOT))] = record
    save_registry(registry)

    return record
