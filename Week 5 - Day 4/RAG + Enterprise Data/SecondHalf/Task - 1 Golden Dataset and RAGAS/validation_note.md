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

- Verified all 15 PDF-related dataset records against the extracted text and page metadata available in the ChromaDB `enterprise_documents` collection.
- Checked the expected answers against the corresponding source filename and page number.
- Verified 13 records from `policy.pdf` and 2 records from `sample.pdf`.
- Checked all 5 unanswerable questions against the available indexed PDF content.
- Confirmed that the requested information for the five unanswerable questions was not present in the inspected indexed content.

**Verification limitation:** The original PDF binaries were not independently available for this verification. The checks were performed against the extracted text and page metadata stored in ChromaDB.

### CSV files

- Checked the original `employees.csv` and `leave_records.csv` files using PowerShell `Import-Csv`.
- Verified all 4 employee records against their employee IDs, names, departments and designations.
- Verified all 4 leave records against their leave IDs, leave types, statuses and durations.
- Confirmed that all 8 expected answers match the original CSV records.

### SQL database

- Connected to the original `mock_hr.db` database in read-only mode using Python `sqlite3`.
- Inspected the database tables and their column structures.
- Verified 3 employee records against the `employees` table.
- Verified 1 annual leave balance against the `leaves` table.
- Verified 3 November 2026 net salary records against the `payslips` table.
- Confirmed that all 7 expected answers match the database records.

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
- All 30 expected answers were checked against the available source evidence.

## 4. Source Verification Results

| Source | Records checked | Result |
|---|---:|---|
| PDF documents | 15/15 | Verified against indexed extracted text |
| CSV files | 8/8 | Verified against original CSV files |
| SQL database | 7/7 | Verified against original SQLite database |
| **Total** | **30/30** | **Source verification completed** |

The five unanswerable questions were also checked against the available indexed PDF content and retain the expected answer `I don't know`.

## 5. Peer Review Status

- Source-level verification has been completed.
- An AI-assisted review of 10 dataset records was prepared separately in `peer_review_10.md`.
- Formal independent peer review by a classmate or trainer is still pending.
- Reviewer name, review date and independent confirmation must be completed by the human reviewer.

## 6. Final Validation Status

The dataset structure, record count, source distribution, required fields and unanswerable-question count passed the local validation checks.

All 30 expected answers were checked against the available source evidence. The PDF verification limitation is documented above.

**Overall status:** Source verification completed. Formal human peer review pending.