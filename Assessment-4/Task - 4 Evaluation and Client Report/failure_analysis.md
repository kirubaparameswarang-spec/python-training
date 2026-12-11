# Failure Analysis â€“ Assessment 4 Task 4



## 1. Evaluation overview



The role-aware evaluation tested 15 golden questions using two retrieval configurations:



\- Vector Search

\- Hybrid Search with Reranking



The dataset contains 12 answerable questions and 3 unanswerable questions.



Both configurations achieved:



\- Hit@3: 12/12 (100%)

\- Answer matches: 12/12 (100%)

\- Correct abstentions: 3/3 (100%)



## 2. Analysis of three selected questions



### Q4 â€“ Leave approval



**Question:** Who must approve an employee's leave before they take time off?



\- Expected chunks: 2, 5

\- Vector retrieved: 2, 5, 15

\- Hybrid retrieved: 5, 2, 15

\- Expected answer: A manager must approve leave before employees take time off.

\- Generated answer: Managers must approve leave before employees take time off.

\- Token F1: 0.8421

\- Answer match: True



**Retrieval analysis:** Both configurations retrieved the relevant chunks. Chunk 15 was unrelated and represents retrieval noise.



**Generation analysis:** The generated answer has the correct meaning. The lower token F1 is caused by the difference between "A manager" and "Managers".



**Classification:** Retrieval noise and lexical evaluation difference. No confirmed generation failure.



### Q12 â€“ Password security



**Question:** What are the company's password security requirements?



\- Expected chunk: 4

\- Vector retrieved: 4, 3, 0

\- Hybrid retrieved: 4, 3, 7

\- Expected answer: Employees must use strong passwords and must not share their login credentials.

\- Generated answer: Employees must use strong passwords and must not share their login credentials with others.

\- Token F1: 0.9167

\- Answer match: True



**Retrieval analysis:** Both configurations ranked the correct chunk first.



**Generation analysis:** The generated answer follows the source wording. The additional words "with others" are present in the retrieved source but missing from the golden reference.



**Classification:** Golden-answer wording mismatch. No retrieval or generation failure confirmed.



### Q9 â€“ Emergency exits



**Question:** What must employees ensure about emergency exits?



\- Expected chunk: 7

\- Vector retrieved: 7, 3, 0

\- Hybrid retrieved: 7, 3, 2

\- Expected answer: Emergency exits must remain clear at all times.

\- Generated answer: Emergency exits must remain clear at all times.

\- Token F1: 1.0000

\- Answer match: True



**Retrieval analysis:** Both configurations ranked the correct chunk first.



**Generation analysis:** The generated answer exactly matches the expected answer.



**Classification:** No failure. This question is included as a representative example from the group of questions scoring 1.0.



## 3. Failure classification summary



| Issue | Finding |

|---|---|

| Retrieval failure | No missing expected chunks in the three selected cases |

| Retrieval noise | Q4 includes an unrelated chunk |

| Generation failure | No confirmed generation failure |

| Evaluation reference mismatch | Q4 and Q12 have harmless wording differences |

| Successful retrieval and generation | Q9 |



## 4. Implemented improvement: Role-based access filtering



The evaluation pipeline was updated to use the access-control module from Task 3.



The retrieval engine now indexes only the chunks accessible to the selected role.



Validation results:



\- Employee-accessible chunks: 8

\- HR-accessible chunks: 16

\- the restricted employee's employee record accessible to employee: False

\- the restricted employee's employee record accessible to HR: True



Question Q10 was assigned the HR role. Both retrieval configurations retrieved chunk 8 and generated the correct answer: the restricted employee has the recorded leave balance.



This improvement prevents unauthorized employee records from entering the employee retrieval context.



## 5. Conclusion



Both retrieval configurations achieved 100% Hit@3, 100% answer matching, and 100% correct abstention on the role-aware golden evaluation.



The selected examples indicate retrieval noise and minor golden-reference wording differences rather than confirmed generation failures.



Role-based retrieval filtering was implemented and independently validated. This strengthens the security of the RAG system while preserving the observed evaluation performance.



**Evaluation limitation:** The token-overlap F1 metric measures lexical similarity and should not be treated as a complete semantic assessment. The RAGAS Q1 pilot scores were generated before role-based filtering and remain preliminary, not security-validated production metrics.


