import json
from pathlib import Path

from src.router import ask_assistant


QUESTIONS = [
    {
        "question": "What are the Earned Leave rules?",
        "expected_route": "policy",
        "check": lambda a: "earned leave" in a.lower(),
    },
    {
        "question": "Explain the maternity leave policy.",
        "expected_route": "policy",
        "check": lambda a: "26" in a and "week" in a.lower(),
    },
    {
        "question": "How does leave encashment work?",
        "expected_route": "policy",
        "check": lambda a: "encash" in a.lower(),
    },
    {
        "question": "How many annual leave days does employee 102 have remaining?",
        "expected_route": "sql",
        "check": lambda a: "16" in a,
    },
    {
        "question": "Show employee 101 payslip for 2025-01.",
        "expected_route": "sql",
        "check": lambda a: any(
            phrase in a.lower() for phrase in ["no payslip", "not found", "no record"]
        ),
    },
    {
        "question": "How many employees are in the IT department?",
        "expected_route": "sql",
        "check": lambda a: "0" in a,
    },
    {
        "question": "Explain the leave policy and check employee 102's leave balance.",
        "expected_route": "mixed",
        "check": lambda a: "16" in a and "policy" in a.lower(),
    },
    {
        "question": "Explain the Earned Leave rules and show employee 101's payslip for 2025-01.",
        "expected_route": "mixed",
        "check": lambda a: (
            "earned leave" in a.lower()
            and any(
                phrase in a.lower()
                for phrase in ["no payslip", "not found", "no record"]
            )
        ),
    },
]


def main():
    results = []

    for index, item in enumerate(QUESTIONS, start=1):
        result = ask_assistant(item["question"])
        routing_correct = result["route"] == item["expected_route"]
        answer_correct = item["check"](result["answer"])

        record = {
            "test_number": index,
            "question": item["question"],
            "expected_route": item["expected_route"],
            "actual_route": result["route"],
            "routing_correct": routing_correct,
            "answer_correct": answer_correct,
            "answer": result["answer"],
            "sources": result["sources"],
            "execution_time_ms": result["execution_time_ms"],
        }
        results.append(record)

        print(
            f"Test {index}: "
            f"routing={'PASS' if routing_correct else 'FAIL'}, "
            f"answer={'PASS' if answer_correct else 'FAIL'}, "
            f"time={result['execution_time_ms']} ms"
        )

    output_path = (
        Path(__file__).resolve().parent.parent / "data" / "evaluation_results.json"
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\nEvaluation summary")
    print(
        f"Routing correct: {sum(r['routing_correct'] for r in results)}/{len(results)}"
    )
    print(
        f"Answers passed:  {sum(r['answer_correct'] for r in results)}/{len(results)}"
    )
    print(f"Results saved:   {output_path}")


if __name__ == "__main__":
    main()
