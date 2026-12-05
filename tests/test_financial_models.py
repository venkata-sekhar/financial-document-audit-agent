
import pytest
from decimal import Decimal
from pydantic import ValidationError

from src.document_processing.financial_models import FinancialRecord


def test_valid_financial_record():
    record = FinancialRecord(
        document_number="PO-1001",
        supplier="ABC Supplies",
        product="Office Chairs",
        quantity="100",
        unit_price="4,000",
        total_amount="4,00,000",
    )

    assert record.quantity == 100
    assert record.unit_price == Decimal("4000")
    assert record.total_amount == Decimal("400000")


def test_expected_total_calculation():
    record = FinancialRecord(
        document_number="PO-1001",
        supplier="ABC Supplies",
        product="Office Chairs",
        quantity="100",
        unit_price="4000",
        total_amount="400000",
    )

    assert record.expected_total == Decimal("400000")


def test_invalid_quantity_rejected():
    with pytest.raises(ValidationError):
        FinancialRecord(
            document_number="PO-1001",
            supplier="ABC Supplies",
            product="Office Chairs",
            quantity="0",
            unit_price="4000",
        )


def test_invalid_unit_price_rejected():
    with pytest.raises(ValidationError):
        FinancialRecord(
            document_number="PO-1001",
            supplier="ABC Supplies",
            product="Office Chairs",
            quantity="100",
            unit_price="invalid",
        )


def test_missing_supplier_rejected():
    with pytest.raises(ValidationError):
        FinancialRecord(
            document_number="PO-1001",
            product="Office Chairs",
            quantity="100",
            unit_price="4000",
        )


def test_missing_total_amount_allowed():
    record = FinancialRecord(
        document_number="PO-1001",
        supplier="ABC Supplies",
        product="Office Chairs",
        quantity="100",
        unit_price="4000",
    )

    assert record.total_amount is None
    assert record.expected_total == Decimal("400000")
