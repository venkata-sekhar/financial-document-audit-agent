
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.rag.vector_store import get_vector_store


def ingest_policy(policy_path: str):
    """
    Read a financial policy, split it into chunks,
    and store the chunks in ChromaDB.
    """

    # Convert the supplied path into a Path object
    file_path = Path(policy_path)

    # Read policy content
    policy_text = file_path.read_text(encoding="utf-8")

    # Create a LangChain Document with metadata
    document = Document(
        page_content=policy_text,
        metadata={
            "source": file_path.name,
            "policy_type": "invoice_payment"
        }
    )

    # Split the policy into smaller overlapping chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=80
    )

    chunks = text_splitter.split_documents([document])

    # Connect to ChromaDB
    vector_store = get_vector_store()

    # Remove older versions of this policy before re-ingesting
    vector_store.delete(
        where={"source": file_path.name}
    )

    # Generate stable IDs for the chunks
    chunk_ids = [
        f"invoice-payment-policy-{index}"
        for index in range(len(chunks))
    ]

    # Store the chunks and their embeddings in ChromaDB
    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    return len(chunks)
