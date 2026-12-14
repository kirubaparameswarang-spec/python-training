# Week 5 – Day 5: Experiment Log

**Project:** Enterprise Document RAG  
**Source:** Saved Week 5 Day 5 result CSVs and failure-analysis report.

**Date clarification:** Dates below are source-artifact last-modified dates, not independently verified experiment execution timestamps.

## Experiment summary

| Artifact date | Experiment / configuration | Metrics (Faithfulness / Answer Relevancy / Context Precision / Context Recall) | What changed | Decision |
|---|---|---|---|---|
| 2026-12-09 | Variant A – Vector only, chunk size 256, overlap 50, top-k 4 | 0.8333 / 0.3911 / 0.8269 / 0.8333 | Baseline vector retrieval using `all-MiniLM-L6-v2`. | Retain as baseline. |
| 2026-12-09 | Variant B – Hybrid search, chunk size 512, overlap 50, top-k 4 | 0.8111 / 0.4149 / 0.8333 / 0.8333 | Changed to hybrid retrieval and increased chunk size from 256 to 512. | Useful hybrid configuration; selected for failure analysis. |
| 2026-12-09 | Variant C – Hybrid search + reranker, chunk size 512, overlap 50, top-k 4 | 0.7500 / 0.6743 / 0.9444 / 1.0000 | Added `cross-encoder/ms-marco-MiniLM-L-6-v2` reranking. | Recommended configuration based on the highest four-metric mean, 0.8422. Faithfulness needs continued attention. |
| 2026-12-11 | Variant B failure-fix rerun – improved generation prompt on eight worst-scoring questions | 0.3750 / 0.2249 / 0.3542 / 0.3750 | Kept retrieval unchanged and improved the prompt to prevent unsupported details and mixing unrelated policy sections. | Keep stricter prompt. It corrected the unsupported reporting-manager detail and preserved supported answers. This targeted subset is not directly comparable with full-dataset scores. |

## One-line learning per experiment

- **A:** Vector-only retrieval provides a useful baseline, but did not produce the best answer relevancy.
- **B:** Hybrid retrieval slightly improved context precision over A, but the combined average remained close.
- **C:** Reranking produced the strongest context precision and recall and the highest combined average, although faithfulness was lower.
- **Failure-fix rerun:** Prompt constraints improved answer relevancy, but five questions correctly abstained because the requested information was absent from the source.

## Metric interpretation and decision

- **Faithfulness:** How well answer claims are supported by retrieved documents.
- **Answer relevancy:** How directly an answer addresses the question.
- **Context precision:** How much retrieved material is relevant.
- **Context recall:** How much of the needed source information was retrieved.

Simple means of the four saved metric averages:

- Variant A: **0.7212**
- Variant B: **0.7232**
- Variant C: **0.8422**
- Failure-fix targeted eight-question rerun: **0.3323**

The failure-fix result covers only eight selected difficult questions, not the full evaluation set.

**Data reconciliation note:** The failure-analysis report records Variant B baseline overall average as 0.7239. Recomputing the simple mean from its four supplied metric averages gives 0.7232. The metric-level CSV values are retained here; the discrepancy should be checked against the original summary.

## Reproducibility: model and software versions

**Model identifiers recorded in configuration**

- Embedding model: `all-MiniLM-L6-v2`
- Reranker model: `cross-encoder/ms-marco-MiniLM-L-6-v2`
- Generator: `GROQ_MODEL` is read from the local `.env`; the exact configured value must be checked locally. Never commit API keys.
- RAGAS judge: `openai/gpt-oss-20b` was used in a later evaluation attempt. Earlier evaluation work also used `openai/gpt-oss-120b` and Gemini judging. These judge configurations should not be treated as identical.

**Verified experiment environment**

- Python: 3.13.17
- RAGAS: 0.4.4
- ChromaDB: 1.5.9
- Sentence Transformers: 6.3.0
- PyTorch: 2.15.0
- Transformers: 5.27.0
- Pandas: 3.1.2
- NumPy: 2.5.5
- Matplotlib: 3.11.2
- Groq SDK: 1.7.0

The complete package list is saved in `requirements-lock.txt`, captured from `FirstHalf/Task 1 - Configuration Comparison/.venv`.

## Limitations and cost

The saved results do not include per-run input/output token counts or dated provider prices. A defensible cost-per-1,000-questions estimate cannot be calculated from the available artifacts. Future experiments should record token usage and model pricing.

The RAGAS judge can also assign low scores to correct abstentions or supported answers. Human review of source evidence remains important.
