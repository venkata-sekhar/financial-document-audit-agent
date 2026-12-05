
from pathlib import Path

from src.document_processing.document_processor import process_document


def test_process_pdf_document():
    result = process_document(
        "data/test_documents/sample_po.pdf"
    )

    assert result["total_records"] == 1
    assert result["processed_records"] == 1
    assert result["records"][0]["document_number"] == "PO-1001"
    assert result["records"][0]["status"] == "passed"


def test_process_docx_document():
    result = process_document(
        "data/test_documents/sample_po.docx"
    )

    assert result["total_records"] == 1
    assert result["processed_records"] == 1
    assert result["records"][0]["document_number"] == "PO-1003"


def test_process_excel_document():
    result = process_document(
        "data/test_documents/sample_po.xlsx"
    )

    assert result["total_records"] == 2
    assert result["processed_records"] == 2

    document_numbers = [
        record["document_number"]
        for record in result["records"]
    ]

    assert document_numbers == ["PO-1001", "PO-1002"]

def test_process_record_with_missing_fields(monkeypatch):
    import src.document_processing.document_processor as processor

    monkeypatch.setattr(
        processor,
        "read_document_as_text",
        lambda file_path: "sample document text"
    )

    monkeypatch.setattr(
        processor,
        "extract_records_from_text",
        lambda text: [
            {
                "document_number": "PO-1004",
                "supplier": "ABC Supplies",
                "product": "Office Chairs",
            }
        ]
    )

    result = processor.process_document("dummy.pdf")

    assert result["total_records"] == 1
    assert result["processed_records"] == 1
    assert result["records"][0]["status"] == "invalid_data"
    assert len(result["records"][0]["errors"]) > 0
