
import sys

from pathlib import Path

TASK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK_DIR / "src"))

from rag import RAGPipeline

rag = RAGPipeline()

questions = [
    "What Wi-Fi band does the camera support?",
    "What is the maximum microSD card capacity supported?",
    "What is the customer support phone number?"
]

for question in questions:
    results = rag.retrieve(question)

    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    for document, metadata, score in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["hybrid_scores"][0]
    ):
        print(f"\nPAGE: {metadata['page']}")
        print(f"HYBRID SCORE: {score:.4f}")
        print("CHUNK TEXT:")
        print(document)
        print("-" * 70)
