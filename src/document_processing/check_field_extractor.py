
from src.document_processing.document_reader import read_document
from src.document_processing.field_extractor import extract_fields_from_text


def main():
    files = [
        "data/test_documents/sample_po.pdf",
        "data/test_documents/sample_po.docx"
    ]

    for file_path in files:
        print("\n" + "=" * 60)
        print(f"DOCUMENT: {file_path}")
        print("=" * 60)

        document_text = read_document(file_path)

        print("RAW EXTRACTED TEXT:")
        print(repr(document_text))


if __name__ == "__main__":
    main()
