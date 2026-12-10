
from src.rag.retriever import retrieve_policy


query = (
    "What should the finance team do when "
    "the invoice quantity exceeds the quantity of goods received?"
)

results = retrieve_policy(query, k=2)

print("\nUser Question:")
print(query)

print("\nRetrieved Policy Evidence:")

for index, document in enumerate(results, start=1):
    print(f"\n--- Result {index} ---")
    print(document.page_content)
    print("Metadata:", document.metadata)
