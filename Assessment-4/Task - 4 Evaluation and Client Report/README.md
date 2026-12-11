# RAG System Evaluation and Client Report

## 1. Project Objective

Evaluate a Retrieval-Augmented Generation (RAG) system using enterprise company documents. Compare two retrieval configurations and review answer quality, retrieval performance, abstention behaviour, and access-control validation.

## 2. Configurations Compared

- **Vector Search:** Retrieves relevant document chunks using semantic vector similarity.
- **Hybrid Search with Reranking:** Combines keyword and semantic retrieval, then reranks retrieved results.

## 3. Golden Dataset

The evaluation dataset contains 15 questions:

- 12 answerable questions.
- 3 unanswerable questions.

The unanswerable questions are used to check whether the system correctly abstains instead of producing unsupported answers.

## 4. Evaluation Results

| Evaluation measure | Vector Search | Hybrid + Reranking |
|---|---:|---:|
| Hit@3 | 100% (12/12) | 100% (12/12) |
| Answer matches | 100% (12/12) | 100% (12/12) |
| Correct abstentions | 100% (3/3) | 100% (3/3) |

Both configurations achieved the same reported results on this dataset. These results do not establish that either configuration is more accurate in production.

## 5. RAGAS Pilot Results

A preliminary RAGAS evaluation was performed using Question 1 only.

| RAGAS measure | Vector Search | Hybrid + Reranking |
|---|---:|---:|
| Faithfulness | 1.00 | 1.00 |
| Answer Relevancy | 0.6691 | 0.6691 |
| Context Precision | 1.00 | 1.00 |
| Context Recall | 1.00 | 1.00 |

**Important:** These are Question 1 pilot results, not full-dataset RAGAS scores. The pilot was collected before the role-based access-control validation.

## 6. Role-Based Access Control Validation

Role-based access filtering was validated separately using the access-control module from Task 3.

Validation results:

- Employee access returned 8 permitted chunks.
- HR access returned 16 permitted chunks.
- HR-only employee records were excluded from employee access and available to HR.
- Policy, data, and mixed-question routing examples were checked.

**Scope clarification:** This was a separate access-control validation. It is not a role-specific evaluation of all 15 golden dataset questions, and the saved 15-question evaluation results should not be interpreted as proving that every question was evaluated under both roles.

## 7. Failure Analysis

The evaluation identified examples where answer wording or retrieved context affected the answer-match measure:

- **Question 4 – Leave approval:** The answer-match score was affected by retrieval noise and wording differences. The recorded F1 score was 0.8421.
- **Question 12 – Password security:** The answer included an additional phrase, affecting lexical overlap. The recorded F1 score was 0.9167.
- **Question 9 – Emergency exits:** The recorded F1 score was 1.00.

These examples show why lexical answer matching should be considered alongside retrieval and semantic quality measures.

## 8. Project Files

- `data/` – Golden evaluation dataset and related data.
- `results/` – Saved evaluation outputs and configuration summaries.
- `src/` – Evaluation, answer-generation, and RAGAS pilot scripts.
- `tests/` – Test directory.
- `client_report.md` – Business-facing evaluation report.
- `experiment_log.md` – Experiment details and observations.
- `failure_analysis.md` – Analysis of evaluation failures and limitations.

## 9. Setup

Create and activate the project virtual environment, then install the required packages:

```powershell
python -m venv .venv-ragas
.\.venv-ragas\Scripts\Activate.ps1
pip install -r "Task - 4 Evaluation and Client Report\requirements.txt"
```
## 10. Re-running Experiments

The saved files in `results/` contain the recorded evaluation outputs.

- `src/evaluate_configs.py` regenerates configuration evaluation results and may overwrite existing result files.
- `src/run_ragas_pilot.py` runs the RAGAS pilot and makes an external Groq API call.

Do not rerun these scripts merely to inspect the existing results. Back up the results first if you intentionally want to regenerate them. The RAGAS pilot should only be run when API usage is approved.

## 11. Limitations

- The golden dataset contains 15 questions and may not represent all real employee queries.
- RAGAS measurements cover only the preliminary Question 1 pilot.
- The RAGAS pilot predates the separate role-based access-control validation.
- Lexical answer-match measures can be affected by wording differences even when answers are substantively similar.
- The evaluation results do not guarantee production performance or establish a measurable advantage for either retrieval configuration.

## 12. Conclusion

Both Vector Search and Hybrid Search with Reranking achieved the same reported results on the current 15-question evaluation dataset.

The hybrid configuration offers keyword and semantic retrieval with reranking, while vector search provides a simpler retrieval pipeline. The current results do not demonstrate a measurable accuracy advantage for either configuration.

A larger and more diverse evaluation dataset, broader RAGAS evaluation, and role-specific end-to-end testing are recommended before making a production selection.

