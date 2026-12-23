
"""Restaurant knowledge retrieval tool."""

from langchain_core.tools import tool

from app.retriever import retrieve_knowledge


@tool
def search_restaurant_knowledge(question: str) -> str:
    """Search restaurant FAQ and knowledge documents for relevant information."""

    results = retrieve_knowledge(question)

    if not results:
        return "No relevant information found in the restaurant knowledge documents."

    return "\n\n".join(results)
