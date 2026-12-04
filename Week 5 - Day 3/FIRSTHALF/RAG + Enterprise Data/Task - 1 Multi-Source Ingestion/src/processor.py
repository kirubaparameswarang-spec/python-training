from pathlib import Path

import pandas as pd
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter


PROJECT_ROOT = Path(__file__).resolve().parent.parent

text_splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)


def split_text(text):
    """Split text into overlapping chunks."""
    return text_splitter.split_text(text)


def process_pdf(path):
    """Extract PDF text page by page and preserve page metadata."""
    path = Path(path)
    reader = PdfReader(str(path))
    chunks = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if not text.strip():
            continue

        for chunk_number, chunk_text in enumerate(split_text(text)):
            chunks.append(
                {
                    "text": chunk_text,
                    "metadata": {
                        "source": path.name,
                        "source_type": "pdf",
                        "page": page_number,
                        "chunk": chunk_number,
                    },
                }
            )

    return chunks


def process_text(path):
    """Process OCR-extracted policy text."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")

    chunks = []

    for chunk_number, chunk_text in enumerate(split_text(text)):
        chunks.append(
            {
                "text": chunk_text,
                "metadata": {
                    "source": "hr_policy.pdf",
                    "source_file": path.name,
                    "source_type": "pdf_ocr",
                    "page": 0,
                    "chunk": chunk_number,
                },
            }
        )

    return chunks


def process_csv(path):
    """Convert CSV rows into searchable text chunks."""
    path = Path(path)
    dataframe = pd.read_csv(path).fillna("")
    chunks = []

    for row_number, row in dataframe.iterrows():
        row_text = " | ".join(f"{column}: {value}" for column, value in row.items())

        for chunk_number, chunk_text in enumerate(split_text(row_text)):
            chunks.append(
                {
                    "text": chunk_text,
                    "metadata": {
                        "source": path.name,
                        "source_type": "csv",
                        "row": int(row_number) + 1,
                        "chunk": chunk_number,
                    },
                }
            )

    return chunks


def process_file(path):
    """Select the correct processor based on file extension."""
    path = Path(path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        return process_pdf(path)

    if extension == ".txt":
        return process_text(path)

    if extension == ".csv":
        return process_csv(path)

    raise ValueError(f"Unsupported file type: {extension}")
