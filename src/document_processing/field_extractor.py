
import re
from decimal import Decimal, InvalidOperation


def extract_fields_from_text(text: str) -> dict:
    """
    Extract common financial document fields
    from extracted document text.
    """

    patterns = {
        "document_number": r"(?:PO|Invoice|GRN)\s*(?:Number|No\.?)\s*:\s*([A-Z0-9-]+)",

        "supplier": r"(?:Supplier|Vendor(?:\s+Name)?)\s*:\s*([^|\n]+)",

        "product": r"(?:Product|Item\s+Description)\s*:\s*([^|\n]+)",

        "quantity": r"(?:(?:Ordered)\s+)?(?:Quan(?:ti|Ɵ)ty|Qty)\s*:\s*([\d,]+)",

        "unit_price": r"(?:Unit\s+Price|Rate)\s*:\s*(?:₹|Rs\.?|INR)?\s*([\d,]+(?:\.\d+)?)",

        "total_amount": r"(?:Total\s+Amount|Amount)\s*:\s*(?:₹|Rs\.?|INR)?\s*([\d,]+(?:\.\d+)?)"
    }

    extracted_data = {}

    for field, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            extracted_data[field] = match.group(1).strip()

    return extracted_data

def extract_records_from_text(text: str) -> list:
    """
    Extract multiple financial records from document text.
    Each record starts with a PO, Invoice, or GRN number.
    """

    if not text or not text.strip():
        return []

    document_pattern = re.compile(
        r"(?:PO|Invoice|GRN)\s*(?:Number|No\.?)\s*:\s*[A-Z0-9-]+",
        re.IGNORECASE
    )

    matches = list(document_pattern.finditer(text))

    # If no document number exists, try extracting one record.
    if not matches:
        record = extract_fields_from_text(text)
        return [record] if record else []

    records = []

    for index, match in enumerate(matches):

        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        record_text = text[start:end]

        record = extract_fields_from_text(record_text)

        if record:
            records.append(record)

    return records

