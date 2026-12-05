from decimal import Decimal

from src.document_processing.financial_models import FinancialRecord


def validate_financial_record(record: FinancialRecord) -> dict:
    """
    Validate the financial consistency of a record.
    """

    expected_total = record.expected_total
    actual_total = record.total_amount

    errors = []
    difference = None

    if actual_total is None:
        errors.append("Total amount is missing.")

    else:
        difference = expected_total - actual_total

        if difference != Decimal("0"):
            errors.append(
                f"Total amount mismatch. "
                f"Expected: {expected_total}, "
                f"Found: {actual_total}, "
                f"Difference: {difference}"
            )

    return {
        "is_valid": len(errors) == 0,
        "expected_total": expected_total,
        "actual_total": actual_total,
        "difference": difference,
        "errors": errors,
    }