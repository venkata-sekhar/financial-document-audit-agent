
from decimal import Decimal

from src.document_processing.financial_models import FinancialRecord
from src.document_processing.financial_validator import (
    validate_financial_record,
)


def create_record(total_amount):
    return FinancialRecord(
        document_number="PO-1001",
        supplier="ABC Supplies",
        product="Office Chairs",
        quantity="100",
        unit_price="4000",
        total_amount=total_amount,
    )


def test_valid_financial_record():
    record = create_record("400000")

    result = validate_financial_record(record)

    assert result["is_valid"] is True
    assert result["expected_total"] == Decimal("400000")
    assert result["difference"] == Decimal("0")
    assert result["errors"] == []


def test_total_amount_mismatch():
    record = create_record("380000")

    result = validate_financial_record(record)

    assert result["is_valid"] is False
    assert result["expected_total"] == Decimal("400000")
    assert result["actual_total"] == Decimal("380000")
    assert result["difference"] == Decimal("20000")
    assert len(result["errors"]) == 1


def test_document_total_higher_than_expected():
    record = create_record("420000")

    result = validate_financial_record(record)

    assert result["is_valid"] is False
    assert result["difference"] == Decimal("-20000")


def test_missing_total_amount():
    record = create_record(None)

    result = validate_financial_record(record)

    assert result["is_valid"] is False
    assert result["actual_total"] is None
    assert result["difference"] is None
    assert "Total amount is missing." in result["errors"]


def test_zero_difference():
    record = create_record("400000.00")

    result = validate_financial_record(record)

    assert result["is_valid"] is True
    assert result["difference"] == Decimal("0.00")
