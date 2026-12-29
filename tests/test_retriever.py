
from app import retriever


class FakeCollection:
    """Small in-memory collection for offline unit tests."""

    def __init__(self):
        self.documents = []

    def upsert(self, ids, documents):
        self.documents = documents

    def count(self):
        return len(self.documents)

    def query(self, query_texts, n_results):
        question = query_texts[0].lower()

        if "vegetarian" in question:
            matches = [
                doc for doc in self.documents
                if "Veg Biryani" in doc
                or "vegetarian food" in doc.lower()
            ]
        else:
            matches = self.documents[:n_results]

        return {"documents": [matches[:n_results]]}


def test_load_knowledge(monkeypatch):
    fake_collection = FakeCollection()
    monkeypatch.setattr(retriever, "collection", fake_collection)

    count = retriever.load_knowledge()

    assert count > 0
    assert fake_collection.count() == count


def test_retrieve_vegetarian_food_information(monkeypatch):
    fake_collection = FakeCollection()
    monkeypatch.setattr(retriever, "collection", fake_collection)

    results = retriever.retrieve_knowledge(
        "Does Tasty Bites serve vegetarian food?"
    )

    assert results
    assert any("Veg Biryani" in document for document in results)
