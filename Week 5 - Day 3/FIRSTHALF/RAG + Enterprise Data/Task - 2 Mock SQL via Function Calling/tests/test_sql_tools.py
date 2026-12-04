import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sql_tools import (
    get_leave_balance,
    get_payslip,
    count_employees,
)


def test_get_leave_balance():
    result = get_leave_balance(102)
    assert result["remaining_days"] == 16
    assert result["name"] == "Rahul"


def test_get_payslip():
    result = get_payslip(102, "2026-11")
    assert result["net_salary"] == 76500.0


def test_count_employees():
    result = count_employees("Engineering")
    assert result["employee_count"] == 2


def test_unknown_employee():
    result = get_leave_balance(999)
    assert "error" in result


def test_unknown_payslip():
    result = get_payslip(999, "2026-11")
    assert "error" in result
