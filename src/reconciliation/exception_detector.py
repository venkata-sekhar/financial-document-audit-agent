
from decimal import Decimal, InvalidOperation

from src.reconciliation.reconciliation import (
    calculate_quantity_discrepancy
)


def detect_missing_documents(
    purchase_order: dict | None,
    goods_receipt: dict | None,
    invoice: dict | None
) -> list:
    """
    Identify missing financial documents in a transaction.
    """

    exceptions = []

    required_documents = {
        "purchase_order": {
            "data": purchase_order,
            "display_name": "Purchase Order"
        },
        "goods_receipt": {
            "data": goods_receipt,
            "display_name": "Goods Receipt Note (GRN)"
        },
        "invoice": {
            "data": invoice,
            "display_name": "Invoice"
        }
    }

    for document_name, document_info in required_documents.items():

        if document_info["data"] is None:
            exceptions.append({
                "exception_type": "MISSING_DOCUMENT",
                "document": document_name,
                "message": f"{document_info['display_name']} is missing."
            })

    return exceptions


def detect_supplier_mismatch(
    purchase_order: dict | None,
    goods_receipt: dict | None,
    invoice: dict | None
) -> list:
    """
    Identify supplier mismatches across financial documents.
    """

    exceptions = []

    # Cannot compare suppliers if any required document is missing.
    if (
        purchase_order is None
        or goods_receipt is None
        or invoice is None
    ):
        return exceptions

    po_supplier = purchase_order.get("supplier")
    grn_supplier = goods_receipt.get("supplier")
    invoice_supplier = invoice.get("supplier")

    if not po_supplier or not grn_supplier or not invoice_supplier:
        return exceptions

    # Normalize supplier names for comparison.
    po_supplier = po_supplier.strip().casefold()
    grn_supplier = grn_supplier.strip().casefold()
    invoice_supplier = invoice_supplier.strip().casefold()

    if not (
        po_supplier == grn_supplier == invoice_supplier
    ):
        exceptions.append({
            "exception_type": "SUPPLIER_MISMATCH",
            "purchase_order_supplier": purchase_order["supplier"],
            "goods_receipt_supplier": goods_receipt["supplier"],
            "invoice_supplier": invoice["supplier"],
            "message": (
                "Supplier names do not match across "
                "the Purchase Order, Goods Receipt Note, and Invoice."
            )
        })

    return exceptions


def detect_product_mismatch(
    purchase_order: dict | None,
    goods_receipt: dict | None,
    invoice: dict | None
) -> list:
    """
    Identify product mismatches across financial documents.
    """

    exceptions = []

    if (
        purchase_order is None
        or goods_receipt is None
        or invoice is None
    ):
        return exceptions

    po_product = purchase_order.get("product")
    grn_product = goods_receipt.get("product")
    invoice_product = invoice.get("product")

    if not po_product or not grn_product or not invoice_product:
        return exceptions

    po_product_normalized = po_product.strip().casefold()
    grn_product_normalized = grn_product.strip().casefold()
    invoice_product_normalized = invoice_product.strip().casefold()

    if not (
        po_product_normalized
        == grn_product_normalized
        == invoice_product_normalized
    ):
        exceptions.append({
            "exception_type": "PRODUCT_MISMATCH",
            "purchase_order_product": po_product,
            "goods_receipt_product": grn_product,
            "invoice_product": invoice_product,
            "message": (
                "Product names do not match across "
                "the Purchase Order, Goods Receipt Note, and Invoice."
            )
        })

    return exceptions


def detect_quantity_mismatch(
    purchase_order: dict | None,
    goods_receipt: dict | None,
    invoice: dict | None
) -> list:
    """
    Identify quantity discrepancies across financial documents.
    """

    exceptions = []

    if (
        purchase_order is None
        or goods_receipt is None
        or invoice is None
    ):
        return exceptions

    required_fields = [
        purchase_order.get("quantity"),
        goods_receipt.get("quantity"),
        invoice.get("quantity"),
        purchase_order.get("unit_price")
    ]

    if any(value is None for value in required_fields):
        return exceptions

    result = calculate_quantity_discrepancy(
        ordered_quantity=purchase_order["quantity"],
        received_quantity=goods_receipt["quantity"],
        invoiced_quantity=invoice["quantity"],
        unit_price=purchase_order["unit_price"]
    )

    if result["received_status"] != "QUANTITY_MATCH":
        exceptions.append({
            "exception_type": "QUANTITY_MISMATCH",
            "ordered_quantity": result["ordered_quantity"],
            "received_quantity": result["received_quantity"],
            "invoiced_quantity": result["invoiced_quantity"],
            "difference": result["invoice_vs_received_difference"],
            "potential_exposure": result["potential_exposure"],
            "message": (
                "Invoiced quantity does not match "
                "the received quantity."
            )
        })

    return exceptions


def detect_price_mismatch(
    purchase_order: dict | None,
    goods_receipt: dict | None,
    invoice: dict | None
) -> list:
    """
    Identify unit-price mismatches across financial documents.
    """

    exceptions = []

    if (
        purchase_order is None
        or goods_receipt is None
        or invoice is None
    ):
        return exceptions

    po_price = purchase_order.get("unit_price")
    grn_price = goods_receipt.get("unit_price")
    invoice_price = invoice.get("unit_price")

    if po_price is None or invoice_price is None:
        return exceptions

    try:
        po_price = Decimal(str(po_price))
        invoice_price = Decimal(str(invoice_price))

        if not po_price.is_finite() or not invoice_price.is_finite():
            return exceptions

    except (InvalidOperation, ValueError, TypeError):
        return exceptions

    if po_price != invoice_price:
        exceptions.append({
            "exception_type": "PRICE_MISMATCH",
            "purchase_order_price": po_price,
            "goods_receipt_price": grn_price,
            "invoice_price": invoice_price,
            "price_difference": invoice_price - po_price,
            "message": (
                "Invoice unit price does not match "
                "the Purchase Order unit price."
            )
        })

    return exceptions


def detect_all_exceptions(
    purchase_order: dict | None,
    goods_receipt: dict | None,
    invoice: dict | None
) -> list:
    """
    Run all financial exception detection rules
    for a transaction.
    """

    exceptions = []

    exceptions.extend(
        detect_missing_documents(
            purchase_order,
            goods_receipt,
            invoice
        )
    )

    exceptions.extend(
        detect_supplier_mismatch(
            purchase_order,
            goods_receipt,
            invoice
        )
    )

    exceptions.extend(
        detect_product_mismatch(
            purchase_order,
            goods_receipt,
            invoice
        )
    )

    exceptions.extend(
        detect_quantity_mismatch(
            purchase_order,
            goods_receipt,
            invoice
        )
    )

    exceptions.extend(
        detect_price_mismatch(
            purchase_order,
            goods_receipt,
            invoice
        )
    )

    return exceptions
