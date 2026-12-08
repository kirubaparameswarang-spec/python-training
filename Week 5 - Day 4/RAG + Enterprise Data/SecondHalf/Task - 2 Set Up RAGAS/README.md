# Task 2 - Set Up RAGAS

## Project Overview

This project evaluates an enterprise RAG pipeline using RAGAS and a 30-question golden dataset.

The dataset covers:
- HR policy PDF retrieval
- Employee CSV lookup
- Leave records
- Mock HR SQL queries
- Unanswerable questions

## Technologies

- Python 3.13
- RAGAS
- ChromaDB
- Sentence Transformers
- Groq API
- Pandas

## Evaluation Metrics

| Metric | Business Explanation |
|---|---|
| Faithfulness | Checks whether answers are supported by retrieved evidence. |
| Answer Relevancy | Checks whether answers directly address the questions. |
| Context Precision | Checks whether retrieved passages are relevant rather than noise. |
| Context Recall | Checks whether retrieval finds the evidence needed to answer. |

## Run the Pipeline

Generate the 30 evaluation records:

```powershell
python -c "from src.pipeline import run_pipeline_for_dataset; run_pipeline_for_dataset(limit=30)"
```

## Run RAGAS Evaluation

Evaluate the first five:

```powershell
python -c "from src.evaluator import run_evaluation; run_evaluation(limit=5)"
```

Evaluate all 30:

```powershell
python -c "from src.evaluator import run_evaluation; run_evaluation(limit=30)"
```

Evaluate Question 17:

```powershell
python -c "from src.evaluator import run_evaluation; run_evaluation(limit=1, start=16)"
```

## Preliminary Results

First-five average scores:

| Metric | Score |
|---|---:|
| Faithfulness | 0.9333 |
| Answer Relevancy | 0.8511 |
| Context Precision | 0.9611 |
| Context Recall | 1.0000 |

The preliminary 30-question averages are incomplete because some evaluations returned NaN after the Groq judge API reached its daily token limit.

## Failure Analysis

### Unanswerable Questions (Q11-Q15)

The system returned "I don't know" for all five questions. All five responses matched the expected abstention answers (5/5).

These questions should be discussed separately because they were intentionally unanswerable.

### Question 1

Faithfulness was 0.6667, indicating that some answer content may not have been fully supported by the retrieved evidence.

### Question 28

The original answer was only "85500.0", which received low answer relevancy. It was updated to a complete sentence, but the updated answer still requires evaluation.

### API Quota Limitation

Some evaluations for Q17-Q19 and Q28 returned NaN because the Groq judge model reached its daily token limit. These missing scores are API quota failures, not evidence of RAG pipeline failures.

## Current Status

- 30-question dataset generated.
- First-five evaluation completed.
- Five correct abstentions verified.
- Individual result files generated.
- Final 30-question evaluation pending successful reruns of incomplete scores.

## Conclusion

This project evaluates evidence-grounded answers and retrieval quality using four RAGAS metrics across PDF, CSV, and SQL sources.

Final averages will be updated after incomplete evaluations are successfully rerun.

## Security

Keep API keys private. Do not commit the .env file or virtual environment to GitHub.