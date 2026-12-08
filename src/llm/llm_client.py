
from langchain_ollama import ChatOllama


def get_llm():
    """
    Create and return a connection to the local Llama 3 model.
    """

    llm = ChatOllama(
        model="llama3:latest",
        temperature=0
    )

    return llm
