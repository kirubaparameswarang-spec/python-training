import sys
from pathlib import Path
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sql_tools import get_leave_balance, get_read_only_connection  # noqa: E402


def test_sql_injection():
    print("\nTEST 1: SQL injection")

    result = get_leave_balance("101 OR 1=1")

    assert result["success"] is False
    print("PASS: Malicious employee ID treated as ordinary input.")


def test_drop_table_blocked():
    print("\nTEST 2: DROP TABLE protection")

    connection = get_read_only_connection()

    try:
        connection.execute("DROP TABLE employees")
        print("FAIL: DROP TABLE unexpectedly succeeded.")
        raise AssertionError("Read-only protection failed.")

    except sqlite3.OperationalError as error:
        print("PASS: Destructive SQL blocked.")
        print("Reason:", error)

    finally:
        connection.close()


def test_table_still_exists():
    print("\nTEST 3: Verify employee table")

    connection = get_read_only_connection()

    try:
        result = connection.execute("SELECT COUNT(*) FROM employees").fetchone()[0]

        assert result == 4
        print("PASS: Employee table still exists.")
        print("Employee records:", result)

    finally:
        connection.close()


if __name__ == "__main__":
    test_sql_injection()
    test_drop_table_blocked()
    test_table_still_exists()

    print("\nAll security tests passed.")
