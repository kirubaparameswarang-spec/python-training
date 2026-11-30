
import json
from pathlib import Path

from extractor import extract_ticket


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "tickets.json"


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        tickets = json.load(file)

    print("STRUCTURED OUTPUT WITH VALIDATION")
    print("=" * 45)

    results = []

    for ticket in tickets:
        print(f"\nTicket {ticket['id']}")
        print("-" * 30)

        result = extract_ticket(ticket["text"])
        results.append(result)

        if result["success"]:
            print(json.dumps(result["data"], indent=4))
        else:
            print("Extraction failed:", result["error"])

    output_file = BASE_DIR / "data" / "results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    successful = sum(1 for result in results if result["success"])

    print("\n" + "=" * 45)
    print(f"Total tickets: {len(tickets)}")
    print(f"Successful extractions: {successful}")
    print(f"Failed extractions: {len(tickets) - successful}")
    print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    main()
