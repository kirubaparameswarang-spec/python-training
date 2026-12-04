import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from sql_tools import (
    get_leave_balance,
    get_payslip,
    count_employees,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_leave_balance",
            "description": "Get an employee's remaining annual leave balance.",
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": "The employee ID",
                    }
                },
                "required": ["emp_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_payslip",
            "description": "Retrieve an employee's payslip for a given month.",
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {"type": "integer"},
                    "month": {
                        "type": "string",
                        "description": "Month in YYYY-MM format",
                    },
                },
                "required": ["emp_id", "month"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "count_employees",
            "description": "Count employees in a department.",
            "parameters": {
                "type": "object",
                "properties": {"department": {"type": "string"}},
                "required": ["department"],
            },
        },
    },
]

FUNCTION_MAP = {
    "get_leave_balance": get_leave_balance,
    "get_payslip": get_payslip,
    "count_employees": count_employees,
}


def ask_sql(question: str):
    """Answer employee-data questions using only approved SQL tools."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are an HR data assistant. Use the provided tools "
                "to answer employee-data questions. Never invent records "
                "or claim data that a tool did not return. If information "
                "is missing, say so clearly."
            ),
        },
        {"role": "user", "content": question},
    ]

    for _ in range(3):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0,
        )

        message = response.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            return message.content or "I could not generate an answer."

        for tool_call in message.tool_calls:
            function_name = tool_call.function.name

            if function_name not in FUNCTION_MAP:
                result = {"error": "Tool is not allowed"}
            else:
                try:
                    arguments = json.loads(tool_call.function.arguments)
                    result = FUNCTION_MAP[function_name](**arguments)
                except (TypeError, ValueError, json.JSONDecodeError):
                    result = {"error": "Invalid function arguments"}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                }
            )

    return "The request exceeded the maximum number of tool-calling rounds."


if __name__ == "__main__":
    question = "How many annual leave days does employee 102 have remaining?"
    print("Question:", question)
    print("Answer:", ask_sql(question))
