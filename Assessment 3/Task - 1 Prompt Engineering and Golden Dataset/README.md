# Task 1 – Prompt Engineering and Golden Dataset

## Project Overview

This project demonstrates prompt engineering techniques for classifying customer support tickets into three categories:

- Billing
- Technical
- Account

It uses two prompt versions (V1 and V2) and a golden dataset containing 12 test cases to evaluate classification accuracy.

## Project Structure

```text
Task - 1 Prompt Engineering and Golden Dataset/
│
├── data/
│   └── golden.jsonl
│
├── prompts/
│   ├── classifier_v1.txt
│   └── classifier_v2.txt
│
├── src/
│   ├── classifier.py
│   └── evaluate.py
│
├── tests/
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Technologies Used

- Python
- Groq API
- Prompt Engineering
- JSONL Golden Dataset
- Python dotenv

## Setup Instructions

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project folder:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Do not upload your `.env` file or API key to GitHub.

### 4. Run evaluation

```bash
python src/evaluate.py
```

## Evaluation

The evaluation script tests both prompt versions against the 12 examples in `data/golden.jsonl`.

It reports:
- Correct predictions
- Incorrect predictions
- Accuracy percentage
- V1 and V2 accuracy comparison

## Prompt Engineering Concepts

- System Prompt Anatomy
- Prompts as Code
- Golden Dataset Testing
- Temperature 0 Evaluation
- Prompt Version Comparison

## Expected Learning Outcome

Understand how structured prompts and golden datasets can be used to evaluate and improve an AI-based customer support ticket classifier.