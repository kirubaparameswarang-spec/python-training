from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")

if not GROQ_MODEL:
    raise ValueError("GROQ_MODEL is missing from .env")

DATA_DIR = ROOT / "data"
SOURCE_DIR = DATA_DIR / "source_documents"
PDF_DIR = SOURCE_DIR / "pdf"
CSV_DIR = SOURCE_DIR / "csv"
SQL_PATH = SOURCE_DIR / "sql" / "mock_hr.db"

GOLDEN_DATASET = DATA_DIR / "golden_30.jsonl"
RESULTS_DIR = ROOT / "results"
CHARTS_DIR = ROOT / "charts"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

CHUNK_OVERLAP = 50
TOP_K = 4

VARIANTS = {
    "A": {
        "name": "Vector only - 256 chunks",
        "chunk_size": 256,
        "hybrid": False,
        "rerank": False,
    },
    "B": {
        "name": "Hybrid search - 512 chunks",
        "chunk_size": 512,
        "hybrid": True,
        "rerank": False,
    },
    "C": {
        "name": "Hybrid + reranker - 512 chunks",
        "chunk_size": 512,
        "hybrid": True,
        "rerank": True,
    },
}

for folder in [RESULTS_DIR, CHARTS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)
