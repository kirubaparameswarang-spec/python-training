
import re
from pathlib import Path

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter


BASE_DIR = Path(__file__).resolve().parent.parent
PDF_PATH = BASE_DIR / "data" / "product_manual.pdf"
CHROMA_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "product_manual"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

STOP_WORDS = {
    "what", "is", "the", "of", "a", "an", "does", "do",
    "how", "i", "to", "for", "it", "and", "in", "on",
    "with", "can", "this", "that", "my", "your", "me",
    "camera", "product", "please", "tell", "about",
    "supported", "support", "suitable", "require", "requires"
}


class RAGPipeline:
    def __init__(self):
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

    def load_pdf(self):
        if not PDF_PATH.exists():
            raise FileNotFoundError(
                f"Product manual not found: {PDF_PATH}"
            )

        reader = PdfReader(str(PDF_PATH))
        documents = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                documents.append({
                    "text": text,
                    "page": page_number
                })

        if not documents:
            raise ValueError("No readable text found in PDF.")

        return documents

    def split_documents(self, documents):
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=50
        )

        chunks = []

        for document in documents:
            page_chunks = splitter.split_text(document["text"])

            for index, chunk in enumerate(page_chunks):
                chunks.append({
                    "text": chunk,
                    "page": document["page"],
                    "id": f"page_{document['page']}_chunk_{index}"
                })

        return chunks

    def index_documents(self):
        documents = self.load_pdf()
        chunks = self.split_documents(documents)

        self.collection.upsert(
            ids=[chunk["id"] for chunk in chunks],
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[
                {"page": chunk["page"]}
                for chunk in chunks
            ],
            embeddings=self.embedding_model.encode(
                [chunk["text"] for chunk in chunks]
            ).tolist()
        )

        return len(chunks)

    def tokenize(self, text):
        text = text.lower().replace("wi-fi", "wifi")
        words = re.findall(r"[a-z0-9]+", text)

        return {
            word for word in words
            if word not in STOP_WORDS
        }

    def retrieve(self, question, top_k=3):
        total_chunks = self.collection.count()

        if total_chunks == 0:
            return {
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]],
                "hybrid_scores": [[]]
            }

        query_embedding = self.embedding_model.encode(
            [question]
        ).tolist()

        # Retrieve all chunks as candidates.
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=total_chunks
        )

        query_terms = self.tokenize(question)

        ranked_chunks = []

        for index, document in enumerate(results["documents"][0]):
            metadata = results["metadatas"][0][index]
            distance = results["distances"][0][index]

            document_terms = self.tokenize(document)

            if query_terms:
                keyword_score = (
                    len(query_terms.intersection(document_terms))
                    / len(query_terms)
                )
            else:
                keyword_score = 0

            semantic_score = max(0, 1 - distance)

            hybrid_score = (
                0.60 * keyword_score
                + 0.40 * semantic_score
            )

            ranked_chunks.append({
                "document": document,
                "metadata": metadata,
                "distance": distance,
                "hybrid_score": hybrid_score
            })

        # Highest hybrid score comes first.
        ranked_chunks.sort(
            key=lambda item: item["hybrid_score"],
            reverse=True
        )

        selected = ranked_chunks[:min(top_k, total_chunks)]

        return {
            "documents": [[item["document"] for item in selected]],
            "metadatas": [[item["metadata"] for item in selected]],
            "distances": [[item["distance"] for item in selected]],
            "hybrid_scores": [[item["hybrid_score"] for item in selected]]
        }
