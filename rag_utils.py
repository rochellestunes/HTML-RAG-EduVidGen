from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Any

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


PDF_DIR = "data/pdfs"
DB_DIR = "vector_store"
COLLECTION_NAME = "eduvidgen_notes"

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class RAGStore:
    def __init__(
        self,
        pdf_dir: str = PDF_DIR,
        db_dir: str = DB_DIR,
        collection_name: str = COLLECTION_NAME,
    ):
        self.pdf_dir = Path(pdf_dir)
        self.db_dir = Path(db_dir)
        self.collection_name = collection_name

        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)

        self.client = chromadb.PersistentClient(path=str(self.db_dir))
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        reader = PdfReader(str(pdf_path))
        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = text.strip()

            if text:
                pages.append(f"[Page {page_number}]\n{text}")

        return "\n\n".join(pages)

    def chunk_text(
        self,
        text: str,
        chunk_size: int = 400,
        overlap: int = 80,
    ) -> List[str]:
        words = text.split()

        if not words:
            return []

        chunks = []
        start = 0

        while start < len(words):
            end = start + chunk_size
            chunk = " ".join(words[start:end])
            chunks.append(chunk)

            start = end - overlap

            if start < 0:
                start = 0

            if start >= len(words):
                break

        return chunks

    def build_store(self, reset: bool = False) -> None:
        self.pdf_dir.mkdir(parents=True, exist_ok=True)
        self.db_dir.mkdir(parents=True, exist_ok=True)

        if reset:
            try:
                self.client.delete_collection(self.collection_name)
            except Exception:
                pass

            self.collection = self.client.get_or_create_collection(
                name=self.collection_name
            )

        pdf_files = list(self.pdf_dir.glob("*.pdf"))

        if not pdf_files:
            print(f"No PDFs found in {self.pdf_dir}")
            return

        total_chunks = 0

        for pdf_path in pdf_files:
            print(f"Reading: {pdf_path.name}")

            full_text = self.extract_text_from_pdf(pdf_path)
            chunks = self.chunk_text(full_text)

            if not chunks:
                print(f"No readable text found in: {pdf_path.name}")
                continue

            ids = []
            documents = []
            metadatas = []
            embeddings = []

            for index, chunk in enumerate(chunks):
                chunk_id = f"{pdf_path.stem}_{index}"

                ids.append(chunk_id)
                documents.append(chunk)
                metadatas.append(
                    {
                        "source": pdf_path.name,
                        "chunk_index": index,
                    }
                )

            embeddings = self.embedding_model.encode(
                documents,
                convert_to_numpy=True,
            ).tolist()

            self.collection.upsert(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
                embeddings=embeddings,
            )

            total_chunks += len(chunks)

        print(f"Vector store built successfully.")
        print(f"Total chunks stored: {total_chunks}")

    def search(
        self,
        query: str,
        top_k: int = 3,
    ) -> List[Dict[str, Any]]:
        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True,
        ).tolist()[0]

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )

        retrieved = []

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc, metadata, distance in zip(documents, metadatas, distances):
            retrieved.append(
                {
                    "text": doc,
                    "source": metadata.get("source", "unknown"),
                    "chunk_index": metadata.get("chunk_index", -1),
                    "distance": distance,
                }
            )

        return retrieved


def build_vector_store(reset: bool = False) -> None:
    store = RAGStore()
    store.build_store(reset=reset)


def retrieve_context(query: str, top_k: int = 5) -> str:
    store = RAGStore()
    results = store.search(query=query, top_k=top_k)

    if not results:
        return ""

    context_blocks = []

    for i, item in enumerate(results, start=1):
        context_blocks.append(
            f"""
[Retrieved Context {i}]
Source: {item['source']}
Chunk: {item['chunk_index']}

{item['text']}
""".strip()
        )

    return "\n\n".join(context_blocks)


if __name__ == "__main__":
    build_vector_store(reset=True)