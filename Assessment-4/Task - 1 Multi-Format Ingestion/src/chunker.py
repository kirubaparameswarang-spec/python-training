from datetime import datetime, date


def create_chunks(documents, chunk_size=512, overlap=50, allowed_roles=None):
    chunks = []

    allowed_roles = allowed_roles or ["employee", "hr"]

    for document in documents:
        text = document["text"].strip()

        if not text:
            continue

        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append(
                    {
                        "text": chunk_text,
                        "metadata": {
                            "source": document["source"],
                            "page_or_section": document["page_or_section"],
                            "created_date": date.today().isoformat(),
                            "last_synced_at": datetime.now().isoformat(
                                timespec="seconds"
                            ),
                            "allowed_roles": allowed_roles,
                        },
                    }
                )

            if end >= len(text):
                break

            start = end - overlap

    return chunks
