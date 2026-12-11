# Client Report – RAG System Evaluation



## Executive Summary



The RAG (Retrieval-Augmented Generation) system was evaluated using 15 questions based on company documents. Two configurations were compared: Vector Search and Hybrid Search with Reranking.



Both configurations achieved 100% Hit@3, 100% answer matches, and 100% correct abstentions on the test dataset.



## Evaluation Results



| Evaluation measure | Vector | Hybrid + Reranking |

|---|---:|---:|

| Hit@3 | 100% | 100% |

| Answer matches | 100% | 100% |

| Correct abstentions | 100% | 100% |



## What the Quality Measures Mean



**Faithfulness**



Faithfulness measures whether the AI's answer is supported by the information retrieved from company documents.



In business terms, high faithfulness means the system is less likely to provide unsupported information. This is important when employees use the assistant to understand company policies and procedures.



The preliminary Question 1 pilot recorded a faithfulness score of 1.0 for both configurations.



**Retrieval Precision**



Retrieval precision measures how relevant the documents retrieved by the system are to the employee's question.



In business terms, high retrieval precision means the assistant is finding useful policy information rather than unrelated documents. This helps the system produce more relevant answers.



The preliminary Question 1 pilot recorded a context precision score of approximately 1.0 for both configurations.



## Security Improvement

Role-based access filtering was implemented and validated separately.

- Employee-accessible chunks: 8.
- HR-accessible chunks: 16.
- The restricted employee leave record was not accessible to the employee role but was accessible to HR.
- Q10 was evaluated using the HR role, and both configurations retrieved the relevant HR record and generated the correct answer.

This validation demonstrates role-based filtering for the tested access scenarios. It does not represent a full 15-question evaluation under both roles.
## Recommendation



Both configurations performed equally on the current test dataset. The hybrid configuration provides keyword and semantic retrieval with reranking, while vector search offers a simpler retrieval pipeline.



The current results do not demonstrate a measurable accuracy advantage for either configuration. Further testing with a larger dataset is recommended before selecting a production configuration.



## Evaluation Limitations



The RAGAS measurements are preliminary Question 1 pilot results, not full-dataset scores. They were collected before the role-based filtering improvement.



The evaluation results demonstrate promising performance on the current test dataset but do not guarantee production performance.



