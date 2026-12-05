
from src.document_processing.document_reader import read_document


files = [
    "data/test_documents/sample_po.pdf",
    "data/test_documents/sample_po.xlsx",
    "data/test_documents/sample_po.docx"
]


for file_path in files:
    print("\n================================")
    print(f"Reading: {file_path}")
    print("================================")

    result = read_document(file_path)

    if isinstance(result, dict):
        for sheet_name, rows in result.items():
            print(f"\nSheet: {sheet_name}")
            for row in rows:
                print(row)
    else:
        print(result)
