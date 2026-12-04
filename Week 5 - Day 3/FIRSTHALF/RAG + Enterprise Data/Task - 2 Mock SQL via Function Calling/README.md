# Task 2 - Mock SQL via Function Calling

An HR assistant combining RAG and safe Groq function calling.

## Features
- HR policy retrieval using Chroma.
- Approved SQL tools: get_leave_balance, get_payslip, count_employees.
- Policy, SQL, and mixed question routing.
- Execution-time logging.

## Setup
Install dependencies: pip install -r requirements.txt
Create .env with GROQ_API_KEY and GROQ_MODEL=openai/gpt-oss-120b.
The Chroma database from Task 1 must exist at the path configured in src/rag.py.

## Run
- python -m src.router
- python -m pytest tests -v
- python -m src.evaluate

## Results
- Routing: 8/8 passed.
- Answer checks: 8/8 passed.
- SQL unit tests: 5/5 passed.

## Security
SQLite is used as a local mock of PostgreSQL-style tables. Only predefined parameterized SQL tools are exposed. .env and .venv are excluded from Git.
