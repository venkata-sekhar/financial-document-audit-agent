
from src.rag.retriever import retrieve_policy
from src.llm.llm_client import get_llm


def generate_policy_answer(query: str):
    """
    Retrieve relevant financial policies and use
    the local Llama 3 model to generate an answer.
    """

    # Step 1: Retrieve relevant policy documents
    retrieved_documents = retrieve_policy(query, k=2)

    # Step 2: Prepare the retrieved policy context
    policy_context = "\n\n".join(
        document.page_content
        for document in retrieved_documents
    )

    # Step 3: Connect to the local Llama 3 model
    llm = get_llm()

    # Step 4: Build the prompt
    
    prompt = f"""
    You are a financial policy assistant.

    Answer the user's question using only the
    financial policy evidence provided below.

    Instructions:
    1. Identify all policy requirements relevant
       to the user's question.
    2. Do not skip any important action mentioned
       in the retrieved evidence.
    3. Clearly identify the responsibilities of
       the finance, receiving, and procurement teams.
    4. Include all supplier resolution options
       mentioned in the policy.
    5. Do not invent policy rules or procedures.
    6. If the evidence does not contain the answer,
       clearly state that the policy does not specify it.
    7. Do not perform financial calculations.

    Structure your answer using:
    - Exception identification
    - Finance team responsibilities
    - Receiving department responsibilities
    - Procurement and supplier resolution
    - Payment approval conditions

    Financial Policy Evidence:
    {policy_context}

    User Question:
    {query}

    Provide a complete, clear and structured answer.
    """


    # Step 5: Generate the answer using Llama 3
    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "retrieved_documents": retrieved_documents
    }
