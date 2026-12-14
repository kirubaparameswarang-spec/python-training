from openai import OpenAI

from config import GROQ_API_KEY, GROQ_MODEL


client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)


SYSTEM_PROMPT = """
You are an enterprise HR document question-answering assistant.

Rules:
1. Answer ONLY using the supplied context.
2. Use only information that directly answers the question.
3. Do not combine details from unrelated policy sections.
4. Do not infer names, roles, dates, amounts, or approval authorities.
5. Every detail in your answer must be explicitly supported by the context.
6. If the context does not contain enough information to answer,
   respond with exactly: I don't know
7. Keep answers concise and factual.
8. Preserve names, dates, amounts, statuses, and numbers exactly.
9. Never invent missing information.
"""


def generate_answer(question, contexts):
    context_text = "\n\n".join(str(context) for context in contexts if context)

    if not context_text.strip():
        context_text = "No relevant context was retrieved."

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Context:\n{context_text}\n\n"
                    f"Question:\n{question}\n\n"
                    "Answer using only the context."
                ),
            },
        ],
        temperature=0,
        max_tokens=250,
    )

    answer = response.choices[0].message.content.strip()
    usage = response.usage

    return {
        "answer": answer,
        "prompt_tokens": usage.prompt_tokens if usage else 0,
        "completion_tokens": usage.completion_tokens if usage else 0,
        "total_tokens": usage.total_tokens if usage else 0,
        "model": GROQ_MODEL,
    }
