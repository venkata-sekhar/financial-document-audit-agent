
from decimal import Decimal, InvalidOperation


def convert_to_decimal(value, field_name):
    """Convert a value to Decimal and validate it."""

    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a valid number.")

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{field_name} must be a valid number.")

    if not number.is_finite():
        raise ValueError(f"{field_name} must be a finite number.")

    if number < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    return number


def calculate_quantity_discrepancy(
    ordered_quantity,
    received_quantity,
    invoiced_quantity,
    unit_price
):
    """
    Compare PO, GRN and invoice quantities.

    Identify differences between:
    1. Invoice and purchase order.
    2. Invoice and goods receipt.
    3. Goods receipt and purchase order.
    """

    ordered = convert_to_decimal(
        ordered_quantity, "Ordered quantity"
    )
    received = convert_to_decimal(
        received_quantity, "Received quantity"
    )
    invoiced = convert_to_decimal(
        invoiced_quantity, "Invoiced quantity"
    )
    price = convert_to_decimal(unit_price, "Unit price")

    # Comparison 1: Invoice vs Purchase Order
    invoice_vs_order = invoiced - ordered

    if invoice_vs_order > 0:
        order_status = "INVOICED_ABOVE_ORDERED"
    elif invoice_vs_order < 0:
        order_status = "INVOICED_BELOW_ORDERED"
    else:
        order_status = "ORDER_QUANTITY_MATCH"

    # Comparison 2: Invoice vs Goods Receipt
    invoice_vs_received = invoiced - received

    if invoice_vs_received > 0:
        received_status = "POTENTIAL_OVER_INVOICING"
    elif invoice_vs_received < 0:
        received_status = "POTENTIAL_UNDER_INVOICING"
    else:
        received_status = "QUANTITY_MATCH"

    # Comparison 3: Goods Receipt vs Purchase Order
    received_vs_order = received - ordered

    if received_vs_order > 0:
        receipt_order_status = "RECEIVED_ABOVE_ORDERED"
    elif received_vs_order < 0:
        receipt_order_status = "RECEIVED_BELOW_ORDERED"
    else:
        receipt_order_status = "RECEIVED_QUANTITY_MATCH"

    # Calculate potential financial exposure
    potential_exposure = (
        max(Decimal("0"), invoice_vs_received) * price
    )

    return {
        "ordered_quantity": ordered,
        "received_quantity": received,
        "invoiced_quantity": invoiced,
        "unit_price": price,
        "invoice_vs_order_difference": invoice_vs_order,
        "invoice_vs_received_difference": invoice_vs_received,
        "received_vs_order_difference": received_vs_order,
        "order_status": order_status,
        "received_status": received_status,
        "receipt_order_status": receipt_order_status,
        "potential_exposure": potential_exposure
    }
