# Golden Dataset – Answer Validation Note

## 1. Dataset Overview

The golden dataset contains 30 question-and-answer pairs stored in `data/golden_30.jsonl`.

| Source | Number of records |
|---|---:|
| PDF documents | 15 |
| CSV files | 8 |
| SQL database | 7 |
| **Total** | **30** |

The dataset includes 5 unanswerable questions. Their expected answer is exactly:

`I don't know`

## 2. How Answers Were Validated

### PDF documents

- Used `pypdf` to extract text from the PDF documents.
- Checked the expected answers against the extracted page content.
- Verified the source filename and page number for answerable questions.
- Checked that the five unanswerable questions request information not provided by the available source documents.

### CSV files

- Loaded `employees.csv` and `leave_records.csv`.
### SQL database

- Checked the SQL question categories and their source labels.
- Verified the dataset distribution across employees, leaves and payslips tables.

## 3. Dataset Structure Validation

The local validation script confirmed:

| Source | Records |
|---|---:|
| policy.pdf | 13 |
| sample.pdf | 2 |
| employees.csv | 4 |
| leave_records.csv | 4 |
| mock_hr.db:employees | 3 |
| mock_hr.db:leaves | 1 |
| mock_hr.db:payslips | 3 |
| **Total** | **30** |

Additional checks:

- Total records: 30.
- Required fields: `question`, `ground_truth`, `source`, and `page`.
- Unanswerable questions: 5.
- Expected answer for unanswerable questions: `I don't know`.
- The PDF, CSV and SQL distribution matches the assignment requirement of 15, 8 and 7 records respectively.

## 4. Validation Status

The record count, source distribution, required fields in the first record, and unanswerable-question count were checked using a local Python script.

Individual answers still require source-level verification. Formal peer review by a classmate or trainer is also pending.
