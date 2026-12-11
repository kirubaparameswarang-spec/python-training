import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BASE_DIR.parent

CHUNKS_PATH = (
    PROJECT_DIR / "Task - 1 Multi-Format Ingestion" / "data" / "indexed_chunks.json"
)


def get_accessible_chunks(role):
    """Return only chunks permitted for the requested role."""

    if role not in ["employee", "hr"]:
        raise ValueError("Invalid role.")

    chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))

    accessible = []

    for chunk in chunks:
        metadata = chunk.get("metadata", {})

        allowed_roles = metadata.get("allowed_roles", ["employee", "hr"])

        if role in allowed_roles:
            accessible.append(chunk)

    return accessible


def route_question(question):
    """Classify a question as policy, data, or mixed."""

    text = question.lower()

    policy_keywords = [
        "policy",
        "hr-204",
        "hr-205",
        "hr-206",
        "annual leave",
        "sick leave",
        "working hours",
        "hazard",
        "safety",
        "emergency exit",
        "leave request",
        "approval",
    ]

    data_keywords = [
        "balance",
        "employee id",
        "employee count",
        "how many employees",
        "department",
        "arun",
        "priya",
        "rahul",
        "meena",
        "leave records",
        "request id",
    ]

    has_policy = any(keyword in text for keyword in policy_keywords)

    has_data = any(keyword in text for keyword in data_keywords)

    if has_policy and has_data:
        return "mixed"

    if has_data:
        return "data"

    return "policy"


if __name__ == "__main__":
    employee_chunks = get_accessible_chunks("employee")
    hr_chunks = get_accessible_chunks("hr")

    print("Employee accessible chunks:", len(employee_chunks))
    print("HR accessible chunks:", len(hr_chunks))

    print("\nQuestion routing examples:")

    questions = [
        "What is the annual leave policy?",
        "What is Arun's leave balance?",
        "What is the annual leave policy and Arun's balance?",
    ]

    for question in questions:
        print(question, "->", route_question(question))
