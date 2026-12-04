from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name: str, version: int, **variables: str) -> str:
    """Load a versioned prompt file and fill its template variables."""
    prompt_path = PROMPTS_DIR / f"{name}_v{version}.txt"

    if not prompt_path.is_file():
        raise FileNotFoundError(f"Prompt file not found: {prompt_path}")

    prompt_template = prompt_path.read_text(encoding="utf-8")
    try:
        return prompt_template.format(**variables)
    except KeyError as exc:
        raise ValueError(f"Missing prompt variable: {exc.args[0]}") from exc


if __name__ == "__main__":
    sample_ticket = "I was charged twice for my subscription."
    rendered_prompt = load_prompt("classifier", 2, ticket=sample_ticket)
    print(rendered_prompt)
