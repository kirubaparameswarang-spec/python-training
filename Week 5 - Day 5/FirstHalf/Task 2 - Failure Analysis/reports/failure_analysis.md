# Task 2 - Failure Analysis

## 1. Objective

The objective of this task is to analyse the eight worst-scoring questions from Variant B (Hybrid Search - 512 chunks).

The analysis identifies whether low scores are caused by retrieval, generation, or evaluator limitations.

## 2. Configuration Used for Failure Analysis

Configuration analysed: Variant B - Hybrid Search, 512 chunks.

Variant B was selected as the target configuration for this failure analysis. The completed Task 1 comparison also evaluated Variant C, which achieved the highest combined average across the four RAGAS metrics.

| Metric | Variant B baseline |
|---|---:|
| Faithfulness | 0.8111 |
| Answer Relevancy | 0.4149 |
| Context Precision | 0.8333 |
| Context Recall | 0.8333 |
| Overall average | 0.7239 |

## 3. Eight Worst-Scoring Questions

The following table shows the eight lowest-scoring questions from Variant B.

| Rank | Question | Faithfulness | Answer Relevancy | Context Precision | Context Recall | Overall |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Annual leave carry-forward days | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2 | Exact overtime payment rate | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 3 | Annual sick leave entitlement | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 4 | Home internet reimbursement amount | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 5 | Exact monthly salary payment date | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2500 |
| 6 | Approval before additional working hours | 0.0000 | 0.4758 | 1.0000 | 1.0000 | 0.6189 |
| 7 | Repeated attendance violations | 1.0000 | 0.0000 | 1.0000 | 1.0000 | 0.7500 |
| 8 | Employee benefit eligibility | 1.0000 | 0.0000 | 1.0000 | 1.0000 | 0.7500 |

## 4. Failure Classification

| Rank | Classification | Analysis |
|---:|---|---|
| 1 | Correct abstention | The PDF does not specify annual leave carry-forward days. The assistant correctly answered "I don't know". |
| 2 | Correct abstention | The PDF does not specify an overtime payment rate. The assistant correctly answered "I don't know". |
| 3 | Correct abstention | The PDF does not specify annual sick leave entitlement days. |
| 4 | Correct abstention | The PDF does not specify a home internet reimbursement amount. |
| 5 | Correct abstention | The payroll section says salaries are processed monthly but does not provide an exact payment date. |
| 6 | Generation failure | The answer added "reporting manager", although the working-hours section only requires approval. This detail came from an unrelated remote-work section. |
| 7 | Evaluator false positive | "Corrective action" is supported by the attendance policy, but Answer Relevancy was scored as zero. |
| 8 | Evaluator false positive | "Employment status and applicable company rules" is supported by the benefits policy, but Answer Relevancy was scored as zero. |

## 5. Targeted Improvements

### 5.1 Generation Improvement

The Task 2 generation prompt was updated with additional rules:

1. Answer only using information that directly answers the question.
2. Do not combine details from unrelated policy sections.
3. Do not infer names, roles, dates, amounts, or approval authorities.
4. Every detail must be explicitly supported by the context.
5. If the context does not contain enough information, respond exactly: "I don't know".

Expected improvement:

The assistant should provide concise answers without adding unsupported details or mixing information from unrelated policy sections.

### 5.2 Retrieval Analysis

No retrieval fix was applied.

The original PDF was checked against the retrieved contexts.

- Questions 1-5 requested information that was absent from the PDF.
- Questions 6-8 already had relevant policy information in the retrieved contexts.
- No genuine retrieval failure was confirmed among these eight questions.

Therefore, changing retrieval settings was not justified by the available evidence.

## 6. Before-and-After Evaluation

All eight questions were regenerated using the improved generation prompt and the same Variant B retrieval configuration.

### 6.1 Regenerated Answer Results

| Question group | Result after prompt improvement |
|---|---|
| Questions 1-5 | Correctly returned "I don't know" because the requested details were absent from the policy context. |
| Question 6 | Removed the unsupported "reporting manager" detail. The answer now states only that approval is required before additional working hours. |
| Question 7 | Retained the policy-supported answer about corrective action. |
| Question 8 | Retained the policy-supported answer about employment status and applicable company rules. |

### 6.2 Completed RAGAS Evaluation

All eight regenerated answers were evaluated. All 32 metric scores were successfully saved, with no missing values.

| Metric | Before (8 questions) | After (8 questions) | Change |
|---|---:|---:|---:|
| Faithfulness | 0.3750 | 0.3750 | 0.0000 |
| Answer Relevancy | 0.0595 | 0.2249 | +0.1654 |
| Context Precision | 0.3750 | 0.3542 | -0.0208 |
| Context Recall | 0.3750 | 0.3750 | 0.0000 |
| Overall average | 0.2961 | 0.3323 | +0.0362 |

### 6.3 After-Evaluation Scores by Question

| Question | Faithfulness | Answer Relevancy | Context Precision | Context Recall |
|---|---:|---:|---:|---:|
| Annual leave carry-forward days | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Exact overtime payment rate | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Annual sick leave entitlement | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Home internet reimbursement amount | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Exact monthly salary payment date | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Approval before additional working hours | 1.0000 | 0.8408 | 1.0000 | 1.0000 |
| Repeated attendance violations | 1.0000 | 0.9582 | 1.0000 | 1.0000 |
| Employee benefit eligibility | 1.0000 | 0.0000 | 0.8333 | 1.0000 |

### 6.4 Evaluation Interpretation

The numerical comparison shows mixed results:

- Answer Relevancy improved from 0.0595 to 0.2249.
- Context Precision decreased slightly from 0.3750 to 0.3542.
- Faithfulness remained at 0.3750.
- Context Recall remained at 0.3750.
- The combined average increased from 0.2961 to 0.3323.

Questions 1-5 were correctly handled as abstentions because the requested information was absent from the source PDF. However, their zero scores lower the aggregate RAGAS averages. These scores should therefore not be interpreted as proof that the abstention behavior was incorrect.

Questions 6 and 7 showed strong improvements in Answer Relevancy after regeneration. Question 8 retained perfect Faithfulness and Context Recall, although its Answer Relevancy score remained zero. This supports the need to interpret evaluator scores alongside manual verification of the source-supported answers.

The numerical results indicate improvement in some metrics, but they do not demonstrate universal improvement across all four metrics.

## 7. Remaining Improvements

If more time were available, the following improvements could be explored:

1. Investigate why semantically correct answers received zero Answer Relevancy scores.
2. Improve the evaluation process to identify possible judge-model inconsistencies.
3. Add more answerable and unanswerable questions to the golden dataset.
4. Improve retrieval for questions involving specific numbers, dates, and policy terms.
5. Experiment with alternative chunk sizes and retrieval parameters.
6. Add source-page citations to generated answers.
7. Test the improved prompt across a larger evaluation dataset.
8. Evaluate abstention quality separately from ordinary answer-quality metrics.

## 8. Conclusion

The analysis shows that low RAGAS scores do not always indicate genuine retrieval or generation failures.

Five questions requested information that was absent from the PDF. The improved prompt correctly returned "I don't know" for these questions. One question showed a genuine generation issue caused by adding an unsupported approval authority. After the prompt improvement, the answer was corrected to state only that approval is required. Two other questions received zero Answer Relevancy scores despite their answers being supported by the source.

The generation prompt was improved to reduce unsupported details and prevent information from unrelated policy sections from being combined. No retrieval fix was applied because the evidence did not establish a genuine retrieval failure.

All eight questions were regenerated and all 32 after-evaluation metric scores were successfully completed and saved. The overall average increased from 0.2961 to 0.3323. Answer Relevancy improved, while Context Precision decreased slightly and Faithfulness and Context Recall remained unchanged.

The results demonstrate a measurable but mixed change after prompt improvement. The remaining evaluator limitations, particularly the treatment of correct abstentions and semantically supported answers, should be considered when interpreting the scores.

The failure analysis, targeted prompt improvement, and numerical before-and-after evaluation are complete.
