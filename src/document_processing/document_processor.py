
from pydantic import ValidationError

from src.document_processing.document_reader import read_document_as_text
from src.document_processing.field_extractor import extract_records_from_text
from src.document_processing.financial_models import FinancialRecord
from src.document_processing.financial_validator import validate_financial_record


def process_document(file_path: str) -> dict:
    """
    Process a financial document from extraction
    through structured validation.
    """

    # 1. Read and normalize document text
    text = read_document_as_text(file_path)

    # 2. Extract individual financial records
    extracted_records = extract_records_from_text(text)

    results = []

    # 3. Validate each extracted record
    for index, extracted_data in enumerate(extracted_records, start=1):

        try:
            financial_record = FinancialRecord(**extracted_data)

        except ValidationError as exc:
            results.append({
                "record_number": index,
                "document_number": extracted_data.get("document_number"),
                "status": "invalid_data",
                "extracted_data": extracted_data,
                "errors": [
                    error["msg"] for error in exc.errors()
                ],
            })
            continue

        # 4. Check financial consistency
        validation_result = validate_financial_record(
            financial_record
        )

        results.append({
            "record_number": index,
            "document_number": financial_record.document_number,
            "status": (
                "passed"
                if validation_result["is_valid"]
                else "financial_exception"
            ),
            "financial_record": financial_record.model_dump(),
            "validation": validation_result,
        })

    return {
        "file_path": file_path,
        "total_records": len(extracted_records),
        "processed_records": len(results),
        "records": results,
    }
