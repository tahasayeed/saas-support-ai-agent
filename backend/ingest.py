from pathlib import Path

import chromadb


BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"
CHROMA_DIR = BASE_DIR / "chroma_db"


def create_vector_database() -> None:
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    try:
        client.delete_collection(name="support_documents")
        print("Old collection deleted.")
    except Exception:
        pass

    collection = client.get_or_create_collection(
        name="support_documents"
    )

    documents = []
    document_ids = []
    metadata = []

    for index, file_path in enumerate(
        KNOWLEDGE_BASE_DIR.glob("*.txt"),
        start=1
    ):
        content = file_path.read_text(encoding="utf-8").strip()

        if not content:
            continue

        documents.append(content)
        document_ids.append(f"document-{index}")
        metadata.append(
            {
                "source": file_path.name
            }
        )

    if not documents:
        raise RuntimeError(
            "No text files were found inside knowledge_base."
        )

    collection.add(
        ids=document_ids,
        documents=documents,
        metadatas=metadata
    )

    print(f"Added {len(documents)} documents to ChromaDB.")

    for item in metadata:
        print(f"Added: {item['source']}")


if __name__ == "__main__":
    create_vector_database()