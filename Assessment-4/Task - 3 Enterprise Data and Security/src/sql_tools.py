import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "enterprise.db"


def get_read_only_connection():
    """Open the enterprise database in read-only mode."""
    database_uri = DB_PATH.resolve().as_uri() + "?mode=ro"

    connection = sqlite3.connect(database_uri, uri=True)

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only = ON")

    return connection


def get_leave_balance(emp_id):
    """Return the leave balance for an employee."""
    connection = get_read_only_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                e.employee_id,
                e.employee_name,
                e.department,
                l.leave_balance
            FROM employees e
            JOIN leave_balances l
                ON e.employee_id = l.employee_id
            WHERE e.employee_id = ?
            """,
            (emp_id,),
        )

        result = cursor.fetchone()

        if result is None:
            return {"success": False, "message": "Employee not found."}

        return {
            "success": True,
            "employee_id": result["employee_id"],
            "employee_name": result["employee_name"],
            "department": result["department"],
            "leave_balance": result["leave_balance"],
        }

    finally:
        connection.close()


def count_employees(department):
    """Count employees in a specified department."""
    connection = get_read_only_connection()

    try:
        cursor = connection.execute(
            """
            SELECT COUNT(*) AS employee_count
            FROM employees
            WHERE department = ?
            """,
            (department,),
        )

        result = cursor.fetchone()

        return {
            "success": True,
            "department": department,
            "employee_count": result["employee_count"],
        }

    finally:
        connection.close()


if __name__ == "__main__":
    print("Arun's leave balance:")
    print(get_leave_balance(101))

    print("\nIT department employee count:")
    print(count_employees("IT"))
