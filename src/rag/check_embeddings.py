from src.rag.embeddings import get_embedding_model


# Initialize the embedding model
embeddings = get_embedding_model()

# Convert text into a numerical vector
text = "Invoices must match the quantity of goods received."

vector = embeddings.embed_query(text)

# Display the results
print("Original Text:")
print(text)

print("\nEmbedding Vector:")
print(vector[:10])

print("\nTotal Dimensions:")
print(len(vector))