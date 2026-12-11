# Task 1 - Golden Dataset and RAGAS Evaluation

## 1. Project Overview

This project builds a 30-question Golden Dataset from multiple enterprise data sources and evaluates a Retrieval-Augmented Generation (RAG) pipeline using RAGAS.

The pipeline retrieves evidence from PDF documents, CSV files, and a SQL database, then generates answers using the Groq API.

## 2. Project Structure

```text
Task - 1 Golden Dataset and RAGAS/
├── config/
├── data/
│   ├── golden_30.jsonl
│   ├── evaluation_results.jsonl
│   └── source data references
├── results/
│   ├── ragas_scores.csv
│   ├── ragas_average_scores.csv
│   └── ragas_scores_partial_backup.csv
├── src/
│   ├── pipeline.py
│   ├── evaluator.py
│   └── evaluator_before_resume.py
├── tests/
│   └── test_golden_dataset.py
├── .env
├── requirements.txt
├── validation_note.md
└── README.md
```

## 3. Golden Dataset

The dataset contains 30 question-and-answer records.

| Source | Questions |
|---|---:|
| PDF documents | 15 |
| CSV files | 8 |
| SQL database | 7 |
| **Total** | **30** |

Each JSONL record contains:
- `question`
- `ground_truth`
- `source`
- `page`

Five questions are unanswerable and use the exact ground truth:

`I don't know`

## 4. RAG Pipeline

The pipeline performs the following steps:

1. Loads questions from `golden_30.jsonl`.
2. Retrieves relevant evidence from PDF documents using ChromaDB.
3. Retrieves matching records from CSV files.
4. Retrieves relevant records from the SQL database.
5. Preserves source and page or row metadata where available.
6. Sends the question and retrieved evidence to the Groq API.
7. Generates answers using an anti-hallucination prompt.
8. Returns `I don't know` when the available evidence does not support an answer.
9. Saves the generated results in `data/evaluation_results.jsonl`.

## 5. RAGAS Evaluation

The project evaluates four RAG metrics.

| Metric | Business Meaning |
|---|---|
| Faithfulness | Measures whether generated answers are supported by retrieved evidence |
| Answer Relevancy | Measures whether answers address the user's question |
| Context Precision | Measures whether retrieved information is relevant |
| Context Recall | Measures whether retrieval contains the necessary information |

### Final Evaluation Results

| Metric | Average Score |
|---|---:|
| Faithfulness | 0.8333 |
| Answer Relevancy | 0.6734 |
| Context Precision | 0.8269 |
| Context Recall | 0.8333 |

**Evaluation status: Complete**

- Total questions: 30
- Fully evaluated questions: 30
- Faithfulness scores: 30/30
- Answer relevancy scores: 30/30
- Context precision scores: 30/30
- Context recall scores: 30/30

All four metrics have scores for all 30 questions. The evaluation results are saved in:

- `results/ragas_scores.csv`
- `results/ragas_average_scores.csv`

### Business Interpretation of Metrics

- **Faithfulness:** Checks whether the AI's answers are supported by the retrieved evidence. A higher score means fewer unsupported claims.
- **Answer Relevancy:** Checks whether the answer actually addresses the user's question. A higher score means more useful and focused answers.
- **Context Precision:** Checks whether the retrieved information is relevant to the question. A higher score means less irrelevant information.
- **Context Recall:** Checks whether the retrieval process finds the information needed to answer the question. A higher score means fewer relevant facts are missed.

### Evaluation Target Comparison

| Metric | Target | Actual | Status |
|---|---:|---:|---|
| Faithfulness | 0.86 | 0.8333 | Below target |
| Answer Relevancy | 0.89 | 0.6734 | Below target |
| Context Precision | 0.78 | 0.8269 | Met |
| Context Recall | 0.83 | 0.8333 | Met |

The scores are reported as measured. No scores have been changed or excluded.


## 6. Automated Tests

Run the automated tests:

```powershell
python -m unittest discover -s ".\tests" -v
```

Validation results:

| Test | Status |
|---|---|
| Dataset contains exactly 30 questions | PASS |
| All records contain required fields | PASS |
| Exactly five unanswerable questions | PASS |
| PDF, CSV, and SQL source distribution | PASS |

**Result: 4 tests passed.**

## 7. Setup and Execution

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Configure environment variables

Create a local `.env` file:

```text
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```
## 8. Validation and Peer Review

Structural validation and automated dataset checks have passed.

The validation note records source verification and dataset distribution.

Peer review of 10 questions is still pending and must be completed before marking that requirement as finished.

## 9. Conclusion

The 30-question Golden Dataset has been created and structurally validated.

The RAG pipeline generated answers for all 30 questions using PDF, CSV and SQL data sources.

All 30 questions have been evaluated using the four RAGAS metrics: Faithfulness, Answer Relevancy, Context Precision and Context Recall.

The evaluation achieved the following average scores:

- Faithfulness: 0.8333
- Answer Relevancy: 0.6734
- Context Precision: 0.8269
- Context Recall: 0.8333

Context Precision and Context Recall met their evaluation targets. Faithfulness and Answer Relevancy were below their targets and may require further improvement.

The dataset's structural validation is complete. Formal peer review of 10 questions by a classmate or trainer remains pending.
