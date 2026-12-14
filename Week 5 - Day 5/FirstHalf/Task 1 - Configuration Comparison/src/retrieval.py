import re
import shutil

import chromadb
from rank_bm25 import BM25Okapi
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import (
    DATA_DIR,
    PDF_DIR,
    CHUNK_OVERLAP,
    TOP_K,
    VARIANTS,
    RERANKER_MODEL,
)


class PDFRetrievalEngine:
    def __init__(self, variant_id):
        self.variant_id = variant_id
        self.settings = VARIANTS[variant_id]
        self.chunk_size = self.settings["chunk_size"]

        self.index_path = DATA_DIR / "indexes" / f"variant_{variant_id}"
        self.index_path.parent.mkdir(parents=True, exist_ok=True)

        self.documents = []
        self.metadatas = []
        self.bm25_by_source = {}
        self.source_indices = {}

        self.client = None
        self.collection = None
        self.reranker = None

    @staticmethod
    def tokenize(text):
        return re.findall(r"\b\w+\b", text.lower())

    def load_pdf_chunks(self):
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        for pdf_path in sorted(PDF_DIR.glob("*.pdf")):
            reader = PdfReader(str(pdf_path))

            for page_number, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""

                if not page_text.strip():
                    continue

                chunks = splitter.split_text(page_text)

                for chunk_number, chunk in enumerate(chunks):
                    self.documents.append(chunk)
                    self.metadatas.append(
                        {
                            "source": pdf_path.name,
                            "page": page_number,
                            "chunk": chunk_number,
                        }
                    )

        if not self.documents:
            raise ValueError("No readable PDF chunks found.")

        for index, metadata in enumerate(self.metadatas):
            source = metadata["source"]
            self.source_indices.setdefault(source, []).append(index)

        for source, indices in self.source_indices.items():
            tokens = [self.tokenize(self.documents[index]) for index in indices]
            self.bm25_by_source[source] = BM25Okapi(tokens)

    def build_index(self):
        if self.index_path.exists():
            shutil.rmtree(self.index_path)

        self.client = chromadb.PersistentClient(path=str(self.index_path))

        self.collection = self.client.get_or_create_collection(
            name="enterprise_documents",
            metadata={"hnsw:space": "cosine"},
        )

        ids = [
            f"{self.metadatas[i]['source']}_{self.metadatas[i]['page']}_{self.metadatas[i]['chunk']}"
            for i in range(len(self.documents))
        ]

        self.collection.add(
            ids=ids,
            documents=self.documents,
            metadatas=self.metadatas,
        )

        return len(self.documents)

    def _vector_search(self, question, source, limit):
        result = self.collection.query(
            query_texts=[question],
            n_results=min(limit, len(self.source_indices[source])),
            where={"source": source},
            include=["documents", "metadatas", "distances"],
        )

        found = []

        for document, metadata, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        ):
            found.append(
                {
                    "text": document,
                    "metadata": metadata,
                    "distance": distance,
                }
            )

        return found

    def _bm25_search(self, question, source, limit):
        indices = self.source_indices[source]
        scores = self.bm25_by_source[source].get_scores(self.tokenize(question))

        ranked = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True,
        )[:limit]

        return [
            {
                "text": self.documents[indices[position]],
                "metadata": self.metadatas[indices[position]],
                "bm25_score": float(scores[position]),
            }
            for position in ranked
        ]

    @staticmethod
    def _rrf(vector_results, bm25_results, k=60):
        fused = {}

        for ranking in [vector_results, bm25_results]:
            for rank, item in enumerate(ranking, start=1):
                key = (
                    item["metadata"]["source"],
                    item["metadata"]["page"],
                    item["metadata"]["chunk"],
                )

                if key not in fused:
                    fused[key] = {
                        "text": item["text"],
                        "metadata": item["metadata"],
                        "rrf_score": 0.0,
                    }

                fused[key]["rrf_score"] += 1 / (k + rank)

        return sorted(
            fused.values(),
            key=lambda item: item["rrf_score"],
            reverse=True,
        )

    def _rerank(self, question, candidates):
        if self.reranker is None:
            from sentence_transformers import CrossEncoder

            self.reranker = CrossEncoder(RERANKER_MODEL)

        pairs = [(question, item["text"]) for item in candidates]

        scores = self.reranker.predict(pairs)

        reranked = []

        for item, score in zip(candidates, scores):
            updated = dict(item)
            updated["reranker_score"] = float(score)
            reranked.append(updated)

        return sorted(
            reranked,
            key=lambda item: item["reranker_score"],
            reverse=True,
        )

    def retrieve(self, question, source):
        if source not in self.source_indices:
            return []

        candidate_count = min(
            max(TOP_K * 4, TOP_K),
            len(self.source_indices[source]),
        )

        vector_results = self._vector_search(
            question,
            source,
            candidate_count,
        )

        if not self.settings["hybrid"]:
            selected = vector_results

        else:
            bm25_results = self._bm25_search(
                question,
                source,
                candidate_count,
            )

            selected = self._rrf(
                vector_results,
                bm25_results,
            )

        if self.settings["rerank"] and selected:
            selected = self._rerank(question, selected)

        return selected[:TOP_K]

    def build(self):
        self.load_pdf_chunks()
        count = self.build_index()

        return {
            "variant": self.variant_id,
            "chunk_size": self.chunk_size,
            "chunks": count,
            "sources": {
                source: len(indices) for source, indices in self.source_indices.items()
            },
            "index_path": str(self.index_path),
        }
