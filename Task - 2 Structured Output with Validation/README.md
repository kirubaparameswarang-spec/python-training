# Assessment 3 – Task 2: Structured Output with Validation

## Overview
This project extracts structured information from customer support tickets using the Groq API, JSON mode, and Pydantic validation.

## Project Structure
```text
Task - 2 Structured Output with Validation/
├── data/
│   ├── tickets.json
│   └── results.json
├── src/
│   ├── models.py
│   ├── extractor.py
│   └── main.py
├── tests/
│   └── test_retry.py
├── .env
├── requirements.txt
└── README.md
```

## Requirements
- Python
- Groq API key
- Pydantic
- Groq Python SDK
- python-dotenv

## Setup
1. Install dependencies:
   `pip install -r requirements.txt`
2. Add your Groq API key to `.env`:
   `GROQ_API_KEY=your_api_key_here`
3. Run the application:
   `python src/main.py`

## Validation
The `TicketInfo` Pydantic model validates:
- customer_name
- product
- issue_type
- urgency (integer between 1 and 5)
- summary

## Retry Mechanism
- The model returns structured JSON.
- Pydantic validates the JSON using `model_validate_json()`.
- If validation fails, the error is sent back to the model.
- The application retries up to three attempts.
- After three failed attempts, it returns a clear failure result without crashing.

## Run Tests
From the Assessment 3 project root:

`python -m unittest discover -s "Task - 2 Structured Output with Validation\tests" -v`

## Concepts Covered
- JSON mode
- Structured data extraction
- Pydantic models
- Data validation
- ValidationError handling
- Retry with error feedback
- Unit testing