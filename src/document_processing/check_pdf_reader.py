from src.document_processing.pdf_reader import extract_text_from_pdf

file_path = "data/test_documents/sample_po.pdf"

text = extract_text_from_pdf(file_path)

print("Extracted PDF Text:")
print("-------------------")
print(text)