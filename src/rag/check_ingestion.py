
from src.rag.document_ingestion import ingest_policy


# Path to our financial policy
policy_path = "data/policies/invoice_payment_policy.txt"

# Ingest the policy into ChromaDB
chunk_count = ingest_policy(policy_path)

print(f"Policy successfully ingested!")
print(f"Total chunks stored: {chunk_count}")
