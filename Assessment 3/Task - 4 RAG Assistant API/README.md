
# RAG Assistant API

## Overview

A Retrieval-Augmented Generation (RAG) API that answers questions using a product manual and classifies customer-support tickets.

The project uses FastAPI, Groq, ChromaDB, and Sentence Transformers.

## Features

- Loads and extracts text from a PDF product manual.
- Splits documents into chunks using RecursiveCharacterTextSplitter.
- Stores document chunks and page metadata in ChromaDB.
- Uses hybrid retrieval combining keyword matching and semantic similarity.
- Retrieves the top 3 relevant chunks.
- Uses an anti-hallucination prompt to answer only from the manual.
- Returns "I don't know." when the answer is unavailable.
- Provides a support-ticket classification endpoint.
- Combines RAG and tool calling through a chat endpoint.

## Project Structure

```text
Task - 4 RAG Assistant API/
│
├── data/
│   └── product_manual.pdf
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   └── rag.py
│
├── tests/
├── .env
├── .gitignore
├── requirements.txt
├── TEST_RESULTS.txt
├── FAILURE_ANALYSIS.txt
├── CHAT_TEST_RESULTS.txt
└── README.md
```

## Technologies

- Python 3.13
- FastAPI
- Uvicorn
- Groq API
- ChromaDB
- Sentence Transformers
- LangChain Text Splitters
- PyPDF
- Pydantic

## Installation

From the Task 4 folder, create a virtual environment:

```powershell
py -3.13 -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep your API key private. The `.env` file is excluded from Git.

## Run the API

From the Assessment 3 project root:

```powershell
python -m uvicorn src.main:app --app-dir "Task - 4 RAG Assistant API" --reload
```

Open Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

### 1. GET /

Checks whether the API is running.

### 2. POST /ask

Answers questions using the product manual.

Example request:

```json
{
  "question": "What Wi-Fi band does the camera support?"
}
```

If the answer is unavailable, the API returns:

```json
{
  "answer": "I don't know.",
  "sources": []
}
```

### 3. POST /classify

Classifies customer-support tickets into Billing, Technical, or Account.

Example request:

```json
{
  "ticket": "I was charged twice for my subscription."
}
```

### 4. POST /chat

Combines RAG retrieval and tool calling.

Available tools:

- `search_product_manual`
- `classify_support_ticket`

Example request:

```json
{
  "message": "What Wi-Fi band does the camera support?"
}
```

## Testing

### RAG API

- 6 answerable questions tested.
- 4 unanswerable questions tested.
- All 10 tests passed.

### Classification API

- Billing: PASS
- Technical: PASS
- Account: PASS

### Chat API

- Product manual search: PASS
- Ticket classification: PASS
- Both tool-selection tests passed.

See:

- `TEST_RESULTS.txt`
- `FAILURE_ANALYSIS.txt`
- `CHAT_TEST_RESULTS.txt`

## Failure Analysis

Initial semantic-only retrieval did not consistently rank the most relevant chunks first.

Hybrid retrieval was implemented using keyword relevance and semantic similarity.

All 10 final RAG API tests passed.

## Security

- API credentials are stored in `.env`.
- `.env` is excluded from Git.
- Virtual environments and generated ChromaDB files are excluded from Git.
