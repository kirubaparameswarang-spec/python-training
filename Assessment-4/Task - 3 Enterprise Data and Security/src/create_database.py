import sqlite3
from pathlib import Path
from openpyxl import load_workbook


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BASE_DIR.parent

EXCEL_PATH = (
    PROJECT_DIR / "Task - 1 Multi-Format Ingestion" / "data" / "leave_records.xlsx"
)

DB_PATH = BASE_DIR / "data" / "enterprise.db"


def create_database():
    workbook = load_workbook(EXCEL_PATH, data_only=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.executescript(
        """
        DROP TABLE IF EXISTS leave_history;
        DROP TABLE IF EXISTS leave_balances;
        DROP TABLE IF EXISTS employees;

        CREATE TABLE employees (
            employee_id INTEGER PRIMARY KEY,
            employee_name TEXT NOT NULL,
            department TEXT NOT NULL
        );

        CREATE TABLE leave_balances (
            employee_id INTEGER PRIMARY KEY,
            leave_balance INTEGER NOT NULL,
            FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id)
        );

        CREATE TABLE leave_history (
            request_id INTEGER PRIMARY KEY,
            employee_id INTEGER NOT NULL,
            leave_type TEXT NOT NULL,
            days INTEGER NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id)
        );
    """
    )

    balance_sheet = workbook["Leave_Balances"]

    for row in balance_sheet.iter_rows(min_row=2, values_only=True):
        employee_id, name, department, balance = row

        cursor.execute(
            """
            INSERT INTO employees
            VALUES (?, ?, ?)
            """,
            (employee_id, name, department),
        )

        cursor.execute(
            """
            INSERT INTO leave_balances
            VALUES (?, ?)
            """,
            (employee_id, balance),
        )

    history_sheet = workbook["Leave_History"]

    for row in history_sheet.iter_rows(min_row=2, values_only=True):
        cursor.execute(
            """
            INSERT INTO leave_history
            VALUES (?, ?, ?, ?, ?)
            """,
            row,
        )

    connection.commit()

    print("Database created:", DB_PATH)
    print("Employees:", cursor.execute("SELECT COUNT(*) FROM employees").fetchone()[0])
    print(
        "Leave balances:",
        cursor.execute("SELECT COUNT(*) FROM leave_balances").fetchone()[0],
    )
    print(
        "Leave history:",
        cursor.execute("SELECT COUNT(*) FROM leave_history").fetchone()[0],
    )

    connection.close()


if __name__ == "__main__":
    create_database()
