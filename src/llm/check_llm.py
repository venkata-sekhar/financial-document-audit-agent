from src.llm.llm_client import get_llm


# Financial document data
po_quantity = 100
grn_quantity = 90
invoice_quantity = 100
unit_price = 500


# Python calculates the discrepancy
missing_quantity = invoice_quantity - grn_quantity
financial_exposure = missing_quantity * unit_price


# Prepare verified results for Llama 3
prompt = f"""
You are a financial document audit assistant.

Analyze the following verified audit results.

Purchase Order quantity: {po_quantity}
Goods Received quantity: {grn_quantity}
Invoice quantity: {invoice_quantity}

Missing quantity: {missing_quantity}
Verified financial exposure: Rs. {financial_exposure}

Explain:
1. What is the discrepancy?
2. What does the financial exposure mean?
3. What action should the finance team take?

Important:
- Use the financial exposure provided above.
- Do not recalculate or change the amount.
- Do not invent additional financial figures.
- Give a clear and concise explanation.
"""


# Get Llama 3
llm = get_llm()

response = llm.invoke(prompt)


# Display results
print("PYTHON-VERIFIED AUDIT RESULTS")
print("--------------------------------")
print(f"Missing Quantity: {missing_quantity}")
print(f"Financial Exposure: Rs. {financial_exposure}")

print("\nLLAMA 3 AUDIT EXPLANATION")
print("--------------------------------")
print(response.content)