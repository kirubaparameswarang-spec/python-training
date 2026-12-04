from database import get_connection


def get_leave_balance(emp_id: int):
    """Return an employee's remaining annual leave balance."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT e.emp_id, e.name, l.leave_type,
                   l.total_days, l.used_days,
                   (l.total_days - l.used_days) AS remaining_days
            FROM employees e
            JOIN leaves l ON e.emp_id = l.emp_id
            WHERE e.emp_id = ?
            """,
            (emp_id,),
        ).fetchone()

    if row is None:
        return {"error": f"Employee {emp_id} not found"}

    return dict(row)


def get_payslip(emp_id: int, month: str):
    """Return an employee's payslip for a specified month."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT e.emp_id, e.name, p.month,
                   p.gross_salary, p.deductions, p.net_salary
            FROM employees e
            JOIN payslips p ON e.emp_id = p.emp_id
            WHERE e.emp_id = ? AND p.month = ?
            """,
            (emp_id, month),
        ).fetchone()

    if row is None:
        return {"error": "Payslip not found for the given employee and month"}

    return dict(row)


def count_employees(department: str):
    """Count employees in a department."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT department, COUNT(*) AS employee_count
            FROM employees
            WHERE LOWER(department) = LOWER(?)
            GROUP BY department
            """,
            (department,),
        ).fetchone()

    if row is None:
        return {"department": department, "employee_count": 0}

    return dict(row)
