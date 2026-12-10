
from src.rag.rag_chain import generate_policy_answer


query = (
    "What should the finance team do when "
    "the invoice quantity exceeds the quantity of goods received?"
)

result = generate_policy_answer(query)

print("\nUSER QUESTION:")
print(query)

print("\nLLAMA 3 ANSWER:")
print(result["answer"])

print("\nRETRIEVED POLICY SOURCES:")

for index, document in enumerate(
    result["retrieved_documents"], start=1
):
    print(f"\nSource {index}:")
    print("File:", document.metadata["source"])
    print("Policy Type:", document.metadata["policy_type"])
    print("Evidence:", document.page_content)
