from src.document_processing.excel_reader import extract_data_from_excel

file_path = "data/test_documents/sample_po.xlsx"

data = extract_data_from_excel(file_path)

print("Extracted Excel Data:")
print("---------------------")

for sheet_name, rows in data.items():
    print(f"\nSheet: {sheet_name}")

    for row in rows:
        print(row)