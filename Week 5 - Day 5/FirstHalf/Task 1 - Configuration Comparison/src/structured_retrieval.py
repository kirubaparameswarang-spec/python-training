import re
import sqlite3
import pandas as pd

from config import CSV_DIR, SQL_PATH


def retrieve_csv(question, source):
    if source == "employees.csv":
        match = re.search(r"employee\s+(\d+)", question, re.I)
        if not match:
            return ""

        employee_id = int(match.group(1))
        df = pd.read_csv(CSV_DIR / source)
        row = df[df["employee_id"] == employee_id]

    elif source == "leave_records.csv":
        match = re.search(r"\b(L\d+)\b", question, re.I)
        if not match:
            return ""

        leave_id = match.group(1)
        df = pd.read_csv(CSV_DIR / source)
        row = df[df["leave_id"].str.upper() == leave_id.upper()]

    else:
        return ""

    if row.empty:
        return ""

    return row.iloc[0].to_dict().__str__()


def retrieve_sql(question, source):
    connection = sqlite3.connect(
        f"file:{SQL_PATH.as_posix()}?mode=ro",
        uri=True,
    )

    try:
        if source == "mock_hr.db:employees":
            match = re.search(r"employee\s+(\d+)", question, re.I)
            if not match:
                return ""

            employee_id = int(match.group(1))

            query = """
                SELECT emp_id, name, department, designation
                FROM employees
                WHERE emp_id = ?
            """
            params = (employee_id,)

        elif source == "mock_hr.db:leaves":
            match = re.search(r"employee\s+(\d+)", question, re.I)
            if not match:
                return ""

            employee_id = int(match.group(1))

            query = """
                SELECT emp_id, leave_type,
                       total_days, used_days,
                       total_days - used_days AS remaining_days
                FROM leaves
                WHERE emp_id = ? AND leave_type = 'Annual'
            """
            params = (employee_id,)

        elif source == "mock_hr.db:payslips":
            match = re.search(r"employee\s+(\d+)", question, re.I)
            if not match:
                return ""

            employee_id = int(match.group(1))

            query = """
                SELECT emp_id, month, net_salary
                FROM payslips
                WHERE emp_id = ? AND month = '2026-11'
            """
            params = (employee_id,)

        else:
            return ""

        cursor = connection.execute(query, params)
        columns = [item[0] for item in cursor.description]
        row = cursor.fetchone()

        if row is None:
            return ""

        return dict(zip(columns, row)).__str__()

    finally:
        connection.close()


def retrieve_structured(question, source):
    if source.endswith(".csv"):
        return retrieve_csv(question, source)

    if source.startswith("mock_hr.db:"):
        return retrieve_sql(question, source)

    return ""
