
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import ValidationError

from models import TicketInfo


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-20b"


def extract_ticket(ticket_text, max_attempts=3):
    messages = [
        {
            "role": "system",
            "content": """
            Extract customer support ticket information.
            Return ONLY a valid JSON object with these fields:
            customer_name, product, issue_type, urgency, summary.

            urgency must be an integer between 1 and 5.
            1 means not urgent; 5 means extremely urgent.
            Do not include Markdown or explanations.
            """
        },
        {
            "role": "user",
            "content": ticket_text
        }
    ]

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=0,
                response_format={"type": "json_object"}
            )

            json_output = response.choices[0].message.content

            ticket_info = TicketInfo.model_validate_json(json_output)

            print(f"Attempt {attempt}: success")

            return {
                "success": True,
                "attempts": attempt,
                "data": ticket_info.model_dump()
            }

        except ValidationError as error:
            print(f"Attempt {attempt}: validation error")
            print(error)

            messages.append({
                "role": "assistant",
                "content": json_output
            })

            messages.append({
                "role": "user",
                "content": (
                    "Your previous JSON failed validation. "
                    "Correct the JSON using this validation error:\n"
                    f"{error}\n"
                    "Return only corrected JSON."
                )
            })

        except Exception as error:
            return {
                "success": False,
                "attempts": attempt,
                "error": str(error)
            }

    return {
        "success": False,
        "attempts": max_attempts,
        "error": "Validation failed after 3 attempts."
    }
