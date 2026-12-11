# Experiment Log â€“ Assessment 4 Task 4



## 1. Experiment objective



Evaluate two Retrieval-Augmented Generation (RAG) configurations using a 15-question golden dataset.



The experiment compares:



1. Vector Search

2. Hybrid Search with Reranking



The evaluation measures retrieval quality, answer matching, and the ability to abstain when information is unavailable.



## 2. Dataset



| Dataset property | Value |

|---|---:|

| Total questions | 15 |

| Answerable questions | 12 |

| Unanswerable questions | 3 |

| Expected retrieval | Top 3 chunks |



The dataset includes HR policy, workplace safety, employee information, and questions that cannot be answered from the available documents.



Q10, concerning the restricted employee's leave balance, is assigned the HR role.



## 3. Configurations tested



### Configuration A â€“ Vector Search



Uses local sentence-transformer embeddings to retrieve relevant document chunks based on semantic similarity.



### Configuration B â€“ Hybrid Search with Reranking



Combines:

- BM25 keyword retrieval

- Vector similarity retrieval

- Reciprocal Rank Fusion

- Cross-encoder reranking



Both configurations use local cached models.



## 4. Role-aware evaluation results



| Metric | Vector | Hybrid + Reranking |

|---|---:|---:|

| Answerable questions | 12 | 12 |

| Hit@3 | 12/12 (100%) | 12/12 (100%) |

| Answer matches | 12/12 (100%) | 12/12 (100%) |

| Correct abstentions | 3/3 (100%) | 3/3 (100%) |



### Observations



- Both configurations retrieved at least one expected chunk for all answerable questions.

- Both configurations generated matching answers for all answerable questions.

- Both configurations correctly abstained on all three unanswerable questions.

- No measurable Hit@3 or answer-match advantage was observed for hybrid reranking on this dataset.



## 5. RAGAS pilot evaluation



A preliminary RAGAS pilot was completed for Question 1 using both configurations.



| RAGAS metric | Vector | Hybrid + Reranking |

|---|---:|---:|

| Faithfulness | 1.0000 | 1.0000 |

| Answer Relevancy | 0.6691 | 0.6691 |

| Context Precision | 1.0000\* | 1.0000\* |

| Context Recall | 1.0000 | 1.0000 |



\*Context Precision was approximately 0.9999999999 before rounding.



**Important limitation:** These are Q1 pilot measurements from the prototype before role-based filtering. They are not full-dataset RAGAS scores and have not been revalidated after the access-control improvement.



## 6. Failure analysis



Three representative questions were examined:



| Question | F1 | Finding |

|---|---:|---|

| Q4 â€“ Leave approval | 0.8421 | Correct meaning; wording difference |

| Q12 â€“ Password security | 0.9167 | Source wording differs from golden reference |

| Q9 â€“ Emergency exits | 1.0000 | Correct retrieval and answer |



The investigation found retrieval noise in Q4, but no confirmed generation failures in these three cases.



See `failure\_analysis.md` for detailed findings.



## 7. Implemented improvement



Role-based access filtering was integrated into the evaluation pipeline.



Validation results:



| Access check | Result |

|---|---|

| Employee-accessible chunks | 8 |

| HR-accessible chunks | 16 |

| the restricted employee record visible to employee | No |

| the restricted employee record visible to HR | Yes |



Q10 was evaluated using the HR role. Both configurations retrieved the relevant HR record and generated the correct answer.



This improvement prevents restricted employee records from entering an employee's retrieval context.



## 8. Output files



- `results/configuration\_results\_role\_aware.csv`

- `results/configuration\_summary\_role\_aware.json`

- `results/ragas\_pilot\_q1\_vector.json`

- `results/ragas\_pilot\_q1\_hybrid\_reranking.json`

- `failure\_analysis.md`



The original baseline filenames were also used by the evaluation script and overwritten during the role-aware run. The separate role-aware copies preserve the completed results.



## 9. Final observations



Both configurations performed equally on the current golden dataset.



The experiment demonstrates:

- Successful top-3 retrieval.

- Correct answer generation under the automatic answer-match evaluation.

- Correct abstention for unanswerable questions.

- Role-based filtering of restricted HR information.



The results apply to this test dataset and should not be interpreted as a guarantee of production performance.



No additional Groq API calls were required for the role-aware evaluation.


