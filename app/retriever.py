
"""Local document retrieval using ChromaDB."""

from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction


ROOT_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_FILE = ROOT_DIR / "data" / "restaurant_knowledge.md"
DB_DIR = ROOT_DIR / "data" / "chroma_db"

embedding_function = DefaultEmbeddingFunction()

client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_or_create_collection(
    name="restaurant_knowledge",
    embedding_function=embedding_function,
)


def load_knowledge():
    """Load the restaurant knowledge document into ChromaDB."""

    content = KNOWLEDGE_FILE.read_text(encoding="utf-8")

    chunks = [
        chunk.strip()
        for chunk in content.split("\n## ")
        if chunk.strip()
    ]

    collection.upsert(
        ids=[f"knowledge-{i}" for i in range(len(chunks))],
        documents=chunks,
    )

    return len(chunks)


def retrieve_knowledge(question: str, top_k: int = 3) -> list[str]:
    """Retrieve relevant knowledge for a customer question."""

    if collection.count() == 0:
        load_knowledge()

    results = collection.query(
        query_texts=[question],
        n_results=min(top_k, collection.count()),
    )

    return results["documents"][0] if results["documents"] else []
