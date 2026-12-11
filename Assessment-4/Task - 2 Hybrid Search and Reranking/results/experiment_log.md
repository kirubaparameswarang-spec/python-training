\# Task 2 – Hybrid Search and Reranking

\## Experiment Log



\### Dataset

\- Total indexed chunks: 16

\- Source documents: 4

\- Evaluation questions: 10

\- Metric: Hit@3



\### Configuration



| Component | Configuration |

|---|---|

| Embedding model | all-MiniLM-L6-v2 |

| Keyword retrieval | BM25 |

| Vector retrieval | Cosine similarity |

| Hybrid fusion | Reciprocal Rank Fusion (RRF) |

| RRF parameter | k = 60 |

| Initial retrieval | Top 20 |

| Reranking model | ms-marco-MiniLM-L-6-v2 |

| Final reranking | Top 5 |

| Evaluation | Hit@3 |



\### Results



| Retrieval Method | Hits | Hit@3 |

|---|---:|---:|

| BM25 | 9/10 | 90% |

| Vector Search | 10/10 | 100% |

| Hybrid + Reranking | 10/10 | 100% |



\### Analysis



1\. BM25 achieved 90% Hit@3 and missed the HR-204 policy-ID question.

2\. Vector search achieved 100% Hit@3 across the evaluation questions.

3\. Hybrid search with reranking also achieved 100% Hit@3.

4\. Hybrid reranking maintained the vector search result but did not improve the Hit@3 score in this dataset.



\### Limitations



\- The evaluation dataset contains only 10 questions.

\- The indexed dataset contains only 16 chunks.

\- The scanned safety document contains some OCR word-joining errors.

\- Results should not be treated as proof of performance on a large enterprise dataset.



\### Conclusion



Vector search and hybrid search with reranking both achieved

100% Hit@3 in this experiment. BM25 achieved 90%.



Hybrid retrieval combines keyword matching and semantic similarity,

while reranking prioritizes the most relevant retrieved chunks.

