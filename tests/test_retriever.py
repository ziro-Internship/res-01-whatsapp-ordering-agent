from app.retriever import load_knowledge, retrieve_knowledge


def test_load_knowledge():
    count = load_knowledge()

    assert count > 0


def test_retrieve_vegetarian_food_information():
    results = retrieve_knowledge("Does Tasty Bites serve vegetarian food?")

    assert results
    assert any(
        "Veg Biryani" in document
        for document in results
    )