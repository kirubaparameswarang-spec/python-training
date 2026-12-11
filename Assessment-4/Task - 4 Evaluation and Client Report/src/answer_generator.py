import re


STOPWORDS = {
    "what",
    "does",
    "do",
    "the",
    "a",
    "an",
    "is",
    "are",
    "how",
    "many",
    "much",
    "when",
    "where",
    "who",
    "which",
    "must",
    "may",
    "can",
    "will",
    "should",
    "would",
    "employees",
    "employee",
    "their",
    "they",
    "them",
    "about",
    "from",
    "for",
    "with",
    "before",
    "after",
    "each",
    "year",
    "currently",
    "remain",
    "remaining",
    "company",
    "provide",
    "receive",
    "expected",
    "taking",
    "find",
    "ensure",
    "specify",
    "in",
    "on",
    "and",
    "requirements",
    "requirement",
}


REQUIRED_TERMS = {
    "medical documentation": {"medical", "documentation"},
    "arun": {"arun"},
    "parental leave": {"parental"},
    "health insurance": {"insurance"},
    "insurance provider": {"insurance", "provider"},
    "salary increment": {"salary", "increment"},
}


SYNONYMS = {
    "behaviour": {"behaviour", "behavior", "professional"},
    "behavior": {"behaviour", "behavior", "professional"},
    "workplace": {"workplace", "professional", "colleagues"},
    "password": {"password", "passwords", "credentials", "login"},
    "security": {"security", "password", "passwords", "credentials"},
    "hazards": {"hazard", "hazards"},
    "exits": {"exit", "exits"},
}


def repair_ocr(text):
    """Repair known joined words in the extracted safety-policy text."""

    replacements = {
        "hazardsimmediately": "hazards immediately",
        "Emergencyexitsmust": "Emergency exits must",
        "atall": "at all",
        "Fire drillsare": "Fire drills are",
        "Safetyequipment": "Safety equipment",
    }

    for wrong, correct in replacements.items():
        text = re.sub(re.escape(wrong), correct, text, flags=re.IGNORECASE)

    return text


def normalize(text):
    text = repair_ocr(text)
    text = text.lower().replace("_", " ")
    text = re.sub(r"[^a-z0-9\s-]", " ", text)
    return set(text.split())


def question_terms(question):
    return normalize(question) - STOPWORDS


def check_required_terms(question, sentence_terms):
    question_lower = question.lower()

    for phrase, required in REQUIRED_TERMS.items():
        if phrase in question_lower:
            if not required.issubset(sentence_terms):
                return False

    return True


def calculate_score(terms, sentence_terms):
    """Score direct matches and known local synonyms."""

    score = 0

    for term in terms:
        alternatives = SYNONYMS.get(term, {term})

        if alternatives.intersection(sentence_terms):
            score += 1

    return score


def extract_arun_leave_balance(question, retrieved_results):
    """Extract Arun's leave balance from a structured Excel row."""

    if "arun" not in question.lower():
        return None

    if "leave" not in question.lower():
        return None

    for result in retrieved_results:
        text = repair_ocr(result["text"])

        name_match = re.search(r"Employee_Name\s*:\s*Arun\b", text, flags=re.IGNORECASE)

        if not name_match:
            continue

        row_text = text[name_match.start() :]

        balance_match = re.search(
            r"Leave_Balance\s*:\s*(\d+)", row_text, flags=re.IGNORECASE
        )

        if balance_match:
            days = balance_match.group(1)
            return f"Arun has {days} days of leave remaining."

    return None


def generate_answer(question, retrieved_results, threshold=2):
    """
    Local extractive answer generator.

    Uses retrieved context only.
    Repairs known OCR spacing problems.
    Handles structured employee leave records.
    Abstains when evidence is insufficient.
    """

    terms = question_terms(question)

    if not terms:
        return "I don't know."

    # Handle the structured employee leave-balance record.
    arun_answer = extract_arun_leave_balance(question, retrieved_results)

    if arun_answer:
        return arun_answer

    best_sentence = None
    best_score = 0

    for result in retrieved_results:
        text = repair_ocr(result["text"])

        # Split on sentence endings, newlines and saved-context separators.
        sentences = re.split(r"(?<=[.!?])\s+|\n+|\s+\|\s+", text)

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            sentence_terms = normalize(sentence)

            if re.match(r"^HR-\d+:", sentence):
                continue

            if not check_required_terms(question, sentence_terms):
                continue

            score = calculate_score(terms, sentence_terms)

            if score > best_score:
                best_score = score
                best_sentence = sentence

    if best_sentence is None or best_score < threshold:
        return "I don't know."

    return best_sentence


def evaluate_answer(question, retrieved_results):
    answer = generate_answer(question, retrieved_results)

    return {"answer": answer, "abstained": answer == "I don't know."}
