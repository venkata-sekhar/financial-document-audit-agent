from langchain_ollama import OllamaEmbeddings


def get_embedding_model():
    """
    Create and return the local Ollama embedding model.
    """

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text:latest"
    )

    return embeddings