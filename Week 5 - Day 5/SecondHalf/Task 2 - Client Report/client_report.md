# Enterprise Document RAG – Client Results Report

## Executive summary
Variant C (hybrid retrieval + reranking, 512-character chunks) achieved the strongest combined result: simple mean 0.8422, versus 0.7212 for A and 0.7232 for B. Recommendation: controlled pilot with human review for important HR decisions.

## Results

| Variant | Faithfulness | Answer relevancy | Context precision | Context recall | Mean |
|---|---:|---:|---:|---:|---:|
| A – Vector only, 256 chunks | 0.8333 | 0.3911 | 0.8269 | 0.8333 | 0.7212 |
| B – Hybrid, 512 chunks | 0.8111 | 0.4149 | 0.8333 | 0.8333 | 0.7232 |
| C – Hybrid + reranker, 512 chunks | 0.7500 | 0.6743 | 0.9444 | 1.0000 | 0.8422 |

**Retrieval precision in plain words:** how much of what the system fetched was actually useful. Variant C scored 0.9444, higher than A and B.

## Can we trust it?
Use it as a document-search assistant with safeguards, not as an autonomous decision-maker. Variant C's faithfulness was 0.7500, so answers still require source evidence and human review for consequential HR matters.

## What if it is wrong?
Show the source passage, abstain with “I don't know” when evidence is missing, route uncertain/high-impact questions to HR, and log corrections for future evaluation.

## Failure-fix rerun
The eight worst Variant B questions were regenerated with stricter grounding rules. Five were correct abstentions because the PDF did not contain the requested facts; one unsupported approval detail was removed; two answers were supported despite low evaluator relevancy scores. The after-rerun mean was 0.3323 versus 0.2961 before on this difficult subset. This is not comparable to the full test-set variant scores.

## Limitations and next steps
Finite test set; automated evaluator inconsistencies; faithfulness below 1.0; no token usage/pricing data; package versions captured in requirements-lock.txt. Next: larger representative test set, human audit, source citations, token tracking, dependency updates, supervised pilot.

See `client_report.docx` for the formatted two-page report and embedded chart.


