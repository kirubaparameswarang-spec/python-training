from database import initialize_database
import os
import json
from pathlib import Path
initialize_database()

from dotenv import load_dotenv
from groq import Groq

from tools import get_customer, get_order_status


# Load environment variables
PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")

client = Groq(api_key=api_key)


# Available Python tools
available_tools = {
    "get_customer": get_customer,
    "get_order_status": get_order_status
}


# Tool definitions for the AI model
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Retrieve customer details using customer ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "Customer ID"
                    }
                },
                "required": ["customer_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Retrieve order details and status using order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "Order ID"
                    }
                },
                "required": ["order_id"]
            }
        }
    }
]


def run_assistant(user_message):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful customer support assistant. "
                "Use the available tools whenever customer or order "
                "information is requested. You may call multiple tools "
                "when necessary. Never invent customer or order details."
            )
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    for _ in range(5):

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message
        messages.append(assistant_message)

        if not assistant_message.tool_calls:
            return assistant_message.content or "No response generated."

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                if function_name not in available_tools:
                    result = {"error": "Invalid tool name"}
                else:
                    result = available_tools[function_name](**arguments)

            except (ValueError, TypeError) as error:
                result = {"error": str(error)}

            except Exception:
                result = {"error": "Tool execution failed"}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    return "Maximum tool calling attempts reached."


def main():

    print("Customer Support Assistant")
    print("Type 'exit' to quit.")

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if not user_input:
            continue

        try:
            answer = run_assistant(user_input)
            print("\nAssistant:", answer)

        except Exception as error:
            print("\nError:", error)


if __name__ == "__main__":
    main()
