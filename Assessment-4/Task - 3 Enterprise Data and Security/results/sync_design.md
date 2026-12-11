\# Connector Synchronization Design



\## 1. Data Source



The enterprise system uses `leave\_records.xlsx` as the source for employee leave balances and leave history.



The workbook contains:

\- `Leave\_Balances` – employee ID, employee name, department, and leave balance.

\- `Leave\_History` – leave request ID, employee ID, leave type, days, and status.



\## 2. Synchronization Schedule



For this assessment, the proposed connector uses a scheduled synchronization every 15 minutes.



The synchronization process:

1\. Reads the source Excel workbook.

2\. Calculates its SHA-256 hash.

3\. Compares the hash with the previously stored hash.

4\. If unchanged, skips ingestion.

5\. If changed, processes the updated workbook and refreshes its indexed records.

6\. Updates the synchronization timestamp.



\## 3. Data Freshness



Every indexed chunk stores the following metadata:



\- `source` – original filename.

\- `page\_or\_section` – page, sheet, or section information.

\- `created\_date` – document creation date.

\- `last\_synced\_at` – most recent successful synchronization timestamp.

\- `allowed\_roles` – roles permitted to access the information.



The `last\_synced\_at` field helps identify stale records and

