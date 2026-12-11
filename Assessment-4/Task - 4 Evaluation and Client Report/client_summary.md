# Client Summary – Assessment 4 Task 4
## RAG System Evaluation and Security Improvement

### 1. Executive Summary

A Retrieval-Augmented Generation (RAG) system was evaluated using a golden dataset of 15 questions. Two configurations were compared: Vector Search and Hybrid Search with Reranking.

Both configurations achieved the same measured results on this test dataset.

### 2. Evaluation Results

| Evaluation metric | Vector Search | Hybrid + Reranking |
|---|---:|---:|
| Answerable questions retrieved (Hit@3) | 12/12 (100%) | 12/12 (100%) |
| Answer matches | 12/12 (100%) | 12/12 (100%) |
| Correct abstentions | 3/3 (100%) | 3/3 (100%) |

The system correctly answered the 12 answerable questions and responded with "I don't know" to all three unanswerable questions.

### 3. Understanding the Key RAGAS Metrics

**Faithfulness – Does the answer stay true to the source?**

Faithfulness measures whether the generated answer is supported by the information retrieved from company documents.

Business value:
- Reduces unsupported or invented answers.
- Improves trust in responses.
- Helps employees receive information grounded in approved documents.

**Context Precision – Did the system retrieve the right information?**

Context Precision measures how relevant the retrieved passages are to the question.

Business value:
- Reduces irrelevant information supplied to the AI.
- Helps the system focus on useful policy content.
- Supports more efficient and auditable information retrieval.

### 4. Preliminary RAGAS Results

A preliminary RAGAS evaluation was performed on Question 1 only.

| RAGAS metric | Vector | Hybrid + Reranking |
|---|---:|---:|
| Faithfulness | 1.0000 | 1.0000 |
| Answer Relevancy | 0.6691 | 0.6691 |
| Context Precision | 1.0000 | 1.0000 |
| Context Recall | 1.0000 | 1.0000 |

These are pilot measurements, not full-dataset RAGAS results. They were generated before role-based filtering and have not been revalidated after that improvement.

### 5. Security Improvement

Role-based access filtering was implemented to protect restricted employee information.

Validation confirmed:
- Employee role: 8 accessible chunks.
- HR role: 16 accessible chunks.
- the restricted employee's leave record was unavailable to employees but accessible to HR.
- The HR question was evaluated using the HR role.

This helps prevent unauthorized employee records from entering the retrieval context.

### 6. Conclusion and Recommendation

Both retrieval configurations performed equally on the current 15-question dataset. Hybrid Search with Reranking did not demonstrate a measurable advantage in Hit@3 or answer matching in this experiment.

The role-based filtering improvement provides an important security safeguard.

Before production deployment, the system should undergo broader RAGAS evaluation after access-control filtering, with additional questions, users, and permission scenarios.

The current results demonstrate successful prototype evaluation, not a guarantee of production performance.

