from src.document_processing.field_extractor import (
    extract_fields_from_text,
    extract_records_from_text,
)


def test_extract_single_record():
    text = """PO Number: PO-1001
Supplier: ABC Supplies
Product: Office Chairs
Ordered Quantity: 100
Unit Price: 4000
Total Amount: 400000"""

    records = extract_records_from_text(text)

    assert len(records) == 1
    assert records[0]["document_number"] == "PO-1001"
    assert records[0]["supplier"] == "ABC Supplies"
    assert records[0]["product"] == "Office Chairs"
    assert records[0]["quantity"] == "100"


def test_extract_multiple_records():
    text = """PO Number: PO-1001 | Supplier: ABC Supplies | Product: Office Chairs | Quantity: 100 | Unit Price: 4000
PO Number: PO-1002 | Supplier: XYZ Traders | Product: Office Tables | Quantity: 50 | Unit Price: 15000"""

    records = extract_records_from_text(text)

    assert len(records) == 2
    assert records[0]["document_number"] == "PO-1001"
    assert records[1]["document_number"] == "PO-1002"
    assert records[0]["supplier"] == "ABC Supplies"
    assert records[1]["supplier"] == "XYZ Traders"


def test_extract_empty_text():
    assert extract_records_from_text("") == []


def test_extract_text_without_document_number():
    text = """Supplier: ABC Supplies
Product: Office Chairs
Quantity: 100"""

    records = extract_records_from_text(text)

    assert len(records) == 1
    assert records[0]["supplier"] == "ABC Supplies"
    assert records[0]["product"] == "Office Chairs"


def test_extract_quantity_with_special_character():
    text = """PO Number: PO-1001
Supplier: ABC Supplies
Product: Office Chairs
Ordered QuanƟty: 100"""

    records = extract_records_from_text(text)

    assert records[0]["quantity"] == "100"


def test_original_field_extractor_still_works():
    text = """PO Number: PO-1001
Supplier: ABC Supplies
Product: Office Chairs"""

    record = extract_fields_from_text(text)

    assert record["document_number"] == "PO-1001"
    assert record["supplier"] == "ABC Supplies"

def test_extract_alternative_invoice_labels():
    text = """Invoice Number: INV-1001
Vendor Name: ABC Supplies
Item Description: Office Chairs
Qty: 10
Rate: 4000
Amount: 40000"""

    record = extract_fields_from_text(text)

    assert record["document_number"] == "INV-1001"
    assert record["supplier"] == "ABC Supplies"
    assert record["product"] == "Office Chairs"
    assert record["quantity"] == "10"
    assert record["unit_price"] == "4000"
    assert record["total_amount"] == "40000"


def test_extract_decimal_financial_amounts():
    text = """Invoice Number: INV-1002
Supplier: ABC Supplies
Product: Office Chairs
Quantity: 10
Unit Price: 5000.75
Total Amount: 50007.50"""

    record = extract_fields_from_text(text)

    assert record["unit_price"] == "5000.75"
    assert record["total_amount"] == "50007.50"


def test_extract_financial_amounts_with_currency():
    text = """Invoice Number: INV-1003
Supplier: ABC Supplies
Product: Office Chairs
Quantity: 10
Unit Price: Rs. 5,000.75
Total Amount: ₹50,007.50"""

    record = extract_fields_from_text(text)

    assert record["unit_price"] == "5,000.75"
    assert record["total_amount"] == "50,007.50"
