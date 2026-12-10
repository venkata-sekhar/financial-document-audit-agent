
from src.rag.vector_store import get_vector_store


def retrieve_policy(query: str, k: int = 2):
    """
    Retrieve the most relevant financial policy chunks
    based on the meaning of the user's question.
    """

    # Connect to ChromaDB
    vector_store = get_vector_store()

    # Search for the most relevant policy chunks
    results = vector_store.similarity_search(
        query,
        k=k
    )

    return results
