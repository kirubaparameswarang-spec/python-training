import re
import sys
import time
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from rag import answer_policy  # noqa: E402
from function_calling import ask_sql  # noqa: E402


def classify_question(question: str) -> str:
    """Route a question to policy RAG, SQL, or both."""
    text = question.lower()

    policy_keywords = [
        "policy",
        "maternity leave",
        "casual leave",
        "earned leave",
        "leave rules",
        "leave approval",
        "leave encashment",
        "eligibility",
        "hr manual",
    ]

    sql_keywords = [
        "payslip",
        "salary",
        "gross pay",
        "net pay",
        "deductions",
        "employee count",
        "how many employees",
        "department",
        "leave balance",
        "remaining days",
        "employee id",
        "emp_id",
    ]

    has_employee_id = bool(re.search(r"\b\d{3,}\b", text))
    needs_policy = any(word in text for word in policy_keywords)
    needs_sql = any(word in text for word in sql_keywords) or has_employee_id

    if needs_policy and needs_sql:
        return "mixed"
    if needs_sql:
        return "sql"
    return "policy"


def ask_assistant(question: str):
    start_time = time.perf_counter()
    route = classify_question(question)

    if route == "policy":
        result = answer_policy(question)
        answer = result["answer"]
        sources = result["sources"]

    elif route == "sql":
        answer = ask_sql(question)
        sources = ["SQLite mock HR database via approved SQL tools"]

    else:
        # Separate the policy question from the employee-data question.
        policy_question = (
            re.split(
                r"\b(?:and\s+)?(?:check|show|get|find)\b",
                question,
                maxsplit=1,
                flags=re.IGNORECASE,
            )[0]
            .strip()
            .rstrip(" ,;")
        )

        policy_result = answer_policy(policy_question or question)

        employee_match = re.search(r"employee\s+(\d+)", question, re.IGNORECASE)
        employee_id = employee_match.group(1) if employee_match else None

        if "payslip" in question.lower():
            month_match = re.search(r"\b\d{4}-\d{2}\b", question)

            if employee_id and month_match:
                sql_question = (
                    f"Show employee {employee_id} payslip "
                    f"for {month_match.group(0)}."
                )
            else:
                sql_question = question

        elif "balance" in question.lower():
            sql_question = (
                f"How many annual leave days does employee "
                f"{employee_id} have remaining?"
            )
        else:
            sql_question = question

        sql_result = ask_sql(sql_question)

        answer = (
            "POLICY INFORMATION:\n"
            + policy_result["answer"]
            + "\n\nEMPLOYEE DATA:\n"
            + sql_result
        )

        sources = policy_result["sources"] + [
            "SQLite mock HR database via approved SQL tools"
        ]

    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

    return {
        "question": question,
        "route": route,
        "answer": answer,
        "sources": sources,
        "execution_time_ms": elapsed_ms,
    }


if __name__ == "__main__":
    questions = [
        "What are the Earned Leave rules?",
        "Explain the maternity leave policy.",
        "How does leave encashment work?",
        "How many annual leave days does employee 102 have remaining?",
        "Show employee 101 payslip for 2025-01.",
        "How many employees are in the IT department?",
        "Explain the leave policy and check employee 102's leave balance.",
        "Explain the Earned Leave rules and show employee 101's payslip for 2025-01.",
    ]

    for question in questions:
        result = ask_assistant(question)

        print("\n" + "=" * 70)
        print("QUESTION:", result["question"])
        print("ROUTE:", result["route"])
        print("ANSWER:", result["answer"])
        print("SOURCES:", result["sources"])
        print("EXECUTION TIME:", result["execution_time_ms"], "ms")
