
import pytest
from decimal import Decimal

from src.reconciliation.reconciliation import (
    calculate_quantity_discrepancy
)


def test_valid_transaction():
    result = calculate_quantity_discrepancy(
        ordered_quantity=100,
        received_quantity=95,
        invoiced_quantity=100,
        unit_price=40000
    )

    assert result["potential_exposure"] == 200000
    assert result["received_status"] == "POTENTIAL_OVER_INVOICING"


def test_negative_quantity_is_rejected():
    with pytest.raises(ValueError):
        calculate_quantity_discrepancy(
            ordered_quantity=100,
            received_quantity=-5,
            invoiced_quantity=100,
            unit_price=40000
        )


def test_invalid_price_is_rejected():
    with pytest.raises(ValueError):
        calculate_quantity_discrepancy(
            ordered_quantity=100,
            received_quantity=100,
            invoiced_quantity=100,
            unit_price="hello"
        )


def test_zero_quantity_is_accepted():
    result = calculate_quantity_discrepancy(
        ordered_quantity=0,
        received_quantity=0,
        invoiced_quantity=0,
        unit_price=100
    )

    assert result["potential_exposure"] == 0


def test_under_invoicing_is_identified():
    result = calculate_quantity_discrepancy(
        ordered_quantity=100,
        received_quantity=100,
        invoiced_quantity=90,
        unit_price=100
    )

    assert result["received_status"] == "POTENTIAL_UNDER_INVOICING"
    assert result["potential_exposure"] == 0



def test_zero_invoice_quantity():
    result = calculate_quantity_discrepancy(
        ordered_quantity=100,
        received_quantity=100,
        invoiced_quantity=0,
        unit_price=500
    )

    assert result["received_status"] == "POTENTIAL_UNDER_INVOICING"
    assert result["potential_exposure"] == Decimal("0")


def test_zero_unit_price():
    result = calculate_quantity_discrepancy(
        ordered_quantity=100,
        received_quantity=100,
        invoiced_quantity=110,
        unit_price=0
    )

    assert result["received_status"] == "POTENTIAL_OVER_INVOICING"
    assert result["potential_exposure"] == Decimal("0")


def test_decimal_quantities():
    result = calculate_quantity_discrepancy(
        ordered_quantity="10.5",
        received_quantity="10.5",
        invoiced_quantity="10.5",
        unit_price="250"
    )

    assert result["received_status"] == "QUANTITY_MATCH"
    assert result["potential_exposure"] == Decimal("0")


def test_partial_invoice():
    result = calculate_quantity_discrepancy(
        ordered_quantity=100,
        received_quantity=100,
        invoiced_quantity=60,
        unit_price=500
    )

    assert result["order_status"] == "INVOICED_BELOW_ORDERED"
    assert result["received_status"] == "POTENTIAL_UNDER_INVOICING"
def test_received_quantity_below_ordered():
    result = calculate_quantity_discrepancy(100, 95, 100, 40000)

    assert result["received_vs_order_difference"] == Decimal("-5")
    assert result["receipt_order_status"] == "RECEIVED_BELOW_ORDERED"


def test_received_quantity_matches_ordered():
    result = calculate_quantity_discrepancy(100, 100, 100, 40000)

    assert result["received_vs_order_difference"] == Decimal("0")
    assert result["receipt_order_status"] == "RECEIVED_QUANTITY_MATCH"


def test_received_quantity_above_ordered():
    result = calculate_quantity_discrepancy(100, 105, 100, 40000)

    assert result["received_vs_order_difference"] == Decimal("5")
    assert result["receipt_order_status"] == "RECEIVED_ABOVE_ORDERED"
