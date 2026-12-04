# Task 1 – Multi-Source Ingestion Pipeline

## Overview

This project implements a multi-source ingestion pipeline for an enterprise RAG system. It processes PDF documents, OCR-extracted policy text, and CSV exports, converts their contents into searchable chunks, and stores them in ChromaDB.

The pipeline uses SHA-256 hashing to detect file changes and skip unchanged files during subsequent ingestion runs.

## Project Structure

```text
Task - 1 Multi-Source Ingestion/
├── data/
│   ├── pdf/
│   │   ├── hr_policy.txt
│   │   ├── policy.pdf
│   │   └── sample.pdf
│   └── csv/
│       ├── employees.csv
│       └── leave_records.csv
├── src/
│   ├── __init__.py
│   ├── hasher.py
│   ├── registry.py
│   ├── processor.py
│   └── ingestion.py
├── tests/
│   ├── test_hasher.py
│   └── test_processor.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Technologies

- Python 3.13
- ChromaDB
- Sentence Transformers
- LangChain Text Splitters
- PyPDF
- Pandas
- SHA-256 hashing

## Features

### 1. PDF Ingestion

- Extracts PDF text page by page.
- Splits extracted text into chunks.
- Preserves source filename and page metadata.

### 2. OCR Text Ingestion

- Processes OCR-extracted text from a scanned HR policy PDF.
- Converts the extracted text into searchable chunks.
- Preserves source document information.

### 3. CSV Ingestion

- Reads employee and leave-record CSV files using Pandas.
- Converts each row into searchable text.
- Preserves source filename, row number, and chunk number.

### 4. Incremental Indexing

- Calculates SHA-256 hashes for source files.
- Compares current hashes with the indexing registry.
- Skips unchanged files.
- Re-indexes changed files.

### 5. Vector Storage

- Stores document chunks and metadata in ChromaDB.
- Uses cosine similarity as the collection distance metric.

## Chunking Configuration

| Setting | Value |
|---|---:|
| Chunk size | 512 |
| Chunk overlap | 50 |

## Installation

Create and activate the virtual environment:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run the Ingestion Pipeline

```powershell
python .\src\ingestion.py
```

## Run Tests

```powershell
python -m unittest discover -s tests -v
```

## Verified Ingestion Results

Initial ingestion:

| Source | Files | Chunks |
|---|---:|---:|
| Direct PDF | 2 | 13 |
| OCR-extracted PDF text | 1 | 191 |
| CSV | 2 | 25 |
| **Total** | **5** | **229** |

Incremental ingestion verification:

- Files detected as unchanged: 5
- Files skipped: 5
- New chunks added: 0
- ChromaDB collection count remained: 229
- Second-run duration: 0.03 seconds

## Test Results

All 4 unit tests passed:

- SHA-256 produces consistent hashes for identical content.
- SHA-256 detects changed file content.
- CSV rows are converted into searchable chunks.
- CSV metadata is preserved correctly.

## Learning Outcomes

- Multi-source document ingestion.
- PDF and OCR text processing.
- CSV-to-text conversion.
- Metadata preservation.
- Incremental indexing using SHA-256.
- Persistent vector storage with ChromaDB.