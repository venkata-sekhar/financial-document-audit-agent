from langchain_chroma import Chroma

from src.rag.embeddings import get_embedding_model


def get_vector_store():
    """
    Create or connect to the persistent ChromaDB collection.
    """

    embeddings = get_embedding_model()

    vector_store = Chroma(
        collection_name="financial_policies",
        embedding_function=embeddings,
        persist_directory="./chroma_db"
    )

    return vector_store