from pathlib import Path
from typing import Any

import chromadb


BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_DIR = BASE_DIR / "chroma_db"

chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = chroma_client.get_or_create_collection(
    name="support_documents"
)


def retrieve_documents(
    question: str,
    number_of_results: int = 2
) -> list[dict[str, Any]]:
    results = collection.query(
        query_texts=[question],
        n_results=number_of_results
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    retrieved_documents = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):
        retrieved_documents.append(
            {
                "content": document,
                "source": metadata.get(
                    "source",
                    "unknown"
                ),
                "distance": distance
            }
        )

    return retrieved_documents


def get_document_count() -> int:
    return collection.count()