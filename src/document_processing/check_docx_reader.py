from src.document_processing.docx_reader import extract_text_from_docx

file_path = "data/test_documents/sample_po.docx"

text = extract_text_from_docx(file_path)

print("Extracted Word Document Text:")
print("-----------------------------")
print(text)