import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "mock_hr.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                emp_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                designation TEXT NOT NULL
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS leaves (
                leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id INTEGER NOT NULL,
                leave_type TEXT NOT NULL,
                total_days INTEGER NOT NULL,
                used_days INTEGER NOT NULL,
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS payslips (
                payslip_id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id INTEGER NOT NULL,
                month TEXT NOT NULL,
                gross_salary REAL NOT NULL,
                deductions REAL NOT NULL,
                net_salary REAL NOT NULL,
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id),
                UNIQUE(emp_id, month)
            )
        """
        )

        cursor.executemany(
            """
            INSERT OR IGNORE INTO employees
            (emp_id, name, department, designation)
            VALUES (?, ?, ?, ?)
        """,
            [
                (101, "Anita", "HR", "HR Manager"),
                (102, "Rahul", "Engineering", "Software Engineer"),
                (103, "Priya", "Finance", "Accountant"),
                (104, "Arjun", "Engineering", "Senior Developer"),
                (105, "Meena", "HR", "HR Executive"),
                (106, "Karthik", "Sales", "Sales Executive"),
            ],
        )

        cursor.executemany(
            """
            INSERT OR IGNORE INTO leaves
            (emp_id, leave_type, total_days, used_days)
            VALUES (?, ?, ?, ?)
        """,
            [
                (101, "Annual", 24, 5),
                (102, "Annual", 24, 8),
                (103, "Annual", 24, 10),
                (104, "Annual", 24, 4),
                (105, "Annual", 24, 12),
                (106, "Annual", 24, 6),
            ],
        )

        cursor.executemany(
            """
            INSERT OR IGNORE INTO payslips
            (emp_id, month, gross_salary, deductions, net_salary)
            VALUES (?, ?, ?, ?, ?)
        """,
            [
                (101, "2026-11", 75000, 7500, 67500),
                (102, "2026-11", 85000, 8500, 76500),
                (103, "2026-11", 65000, 6500, 58500),
                (104, "2026-11", 95000, 9500, 85500),
                (105, "2026-11", 55000, 5500, 49500),
                (106, "2026-11", 60000, 6000, 54000),
            ],
        )

        connection.commit()


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized: {DB_PATH}")
