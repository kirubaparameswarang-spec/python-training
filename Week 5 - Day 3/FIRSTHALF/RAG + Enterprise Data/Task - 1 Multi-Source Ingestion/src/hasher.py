import hashlib
from pathlib import Path


def file_hash(path):
    """Return the SHA-256 hash of a file."""
    sha256 = hashlib.sha256()

    with Path(path).open("rb") as file:
        for block in iter(lambda: file.read(8192), b""):
            sha256.update(block)

    return sha256.hexdigest()
