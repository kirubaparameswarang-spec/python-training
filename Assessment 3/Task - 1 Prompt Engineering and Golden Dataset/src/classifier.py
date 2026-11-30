
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = BASE_DIR / "prompts"

# Load environment variables
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")

# Initialize Groq client
client = Groq(api_key=API_KEY)


def classify_ticket(ticket: str, version: str = "v1") -> str:
    """
    Classify a support ticket using the selected prompt version.
    """

    if version not in ("v1", "v2"):
        raise ValueError("Version must be v1 or v2")

    prompt_file = PROMPTS_DIR / f"classifier_{version}.txt"

    with open(prompt_file, "r", encoding="utf-8") as file:
        prompt_template = file.read()

    prompt = prompt_template.replace("{ticket}", ticket)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Follow the classification instructions exactly. "
                    "Return only Billing, Technical, or Account."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0,
        max_completion_tokens=256
    )

    if not response.choices:
        raise ValueError("Groq returned an empty response")

    result = response.choices[0].message.content

    if not result:
        raise ValueError("Groq returned an empty response")

    result = result.strip()

    match = re.search(
        r"\b(Billing|Technical|Account)\b",
        result,
        re.IGNORECASE
    )

    if not match:
        raise ValueError(f"Invalid category returned by Groq: {result}")

    category = match.group(1).capitalize()

    return category
