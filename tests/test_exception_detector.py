from src.reconciliation.exception_detector import (
    detect_missing_documents,
    detect_supplier_mismatch,
    detect_product_mismatch,
    detect_quantity_mismatch,
    detect_price_mismatch,
    detect_all_exceptions
)
from decimal import Decimal
def test_missing_goods_receipt():
    result = detect_missing_documents(
        purchase_order={"document_number": "PO-1001"},
        goods_receipt=None,
        invoice={"document_number": "INV-1001"}
    )

    assert len(result) == 1
    assert result[0]["exception_type"] == "MISSING_DOCUMENT"
    assert result[0]["document"] == "goods_receipt"
    assert result[0]["message"] == "Goods Receipt Note (GRN) is missing."
def test_missing_invoice():
    result = detect_missing_documents(
        purchase_order={"document_number": "PO-1001"},
        goods_receipt={"document_number": "GRN-1001"},
        invoice=None
    )

    assert len(result) == 1
    assert result[0]["exception_type"] == "MISSING_DOCUMENT"
    assert result[0]["document"] == "invoice"


def test_no_missing_documents():
    result = detect_missing_documents(
        purchase_order={"document_number": "PO-1001"},
        goods_receipt={"document_number": "GRN-1001"},
        invoice={"document_number": "INV-1001"}
    )

    assert result == []
def test_supplier_mismatch_detected():
    result = detect_supplier_mismatch(
        purchase_order={"supplier": "ABC Technologies"},
        goods_receipt={"supplier": "ABC Technologies"},
        invoice={"supplier": "XYZ Technologies"}
    )

    assert len(result) == 1
    assert result[0]["exception_type"] == "SUPPLIER_MISMATCH"


def test_suppliers_match():
    result = detect_supplier_mismatch(
        purchase_order={"supplier": "ABC Technologies"},
        goods_receipt={"supplier": "abc technologies"},
        invoice={"supplier": " ABC Technologies "}
    )

    assert result == []
def test_product_mismatch_detected():
    result = detect_product_mismatch(
        purchase_order={"product": "Laptop"},
        goods_receipt={"product": "Laptop"},
        invoice={"product": "Monitor"}
    )

    assert len(result) == 1
    assert result[0]["exception_type"] == "PRODUCT_MISMATCH"


def test_products_match():
    result = detect_product_mismatch(
        purchase_order={"product": "Laptop"},
        goods_receipt={"product": "laptop"},
        invoice={"product": " Laptop "}
    )

    assert result == []
def test_quantity_mismatch_detected():
    result = detect_quantity_mismatch(
        purchase_order={
            "quantity": 100,
            "unit_price": 40000
        },
        goods_receipt={"quantity": 95},
        invoice={"quantity": 100}
    )

    assert len(result) == 1
    assert result[0]["exception_type"] == "QUANTITY_MISMATCH"
    assert result[0]["difference"] == 5
    assert result[0]["potential_exposure"] == 200000


def test_quantity_match():
    result = detect_quantity_mismatch(
        purchase_order={
            "quantity": 100,
            "unit_price": 40000
        },
        goods_receipt={"quantity": 100},
        invoice={"quantity": 100}
    )

    assert result == []
def test_price_mismatch_detected():
    result = detect_price_mismatch(
        purchase_order={"unit_price": 40000},
        goods_receipt={"quantity": 100},
        invoice={"unit_price": 45000}
    )

    assert len(result) == 1
    assert result[0]["exception_type"] == "PRICE_MISMATCH"
    assert result[0]["price_difference"] == Decimal("5000")


def test_price_match():
    result = detect_price_mismatch(
        purchase_order={"unit_price": 40000},
        goods_receipt={"quantity": 100},
        invoice={"unit_price": 40000}
    )

    assert result == []
def test_detect_all_exceptions():
    result = detect_all_exceptions(
        purchase_order={
            "supplier": "ABC Technologies",
            "product": "Laptop",
            "quantity": 100,
            "unit_price": 40000
        },
        goods_receipt={
            "supplier": "ABC Technologies",
            "product": "Laptop",
            "quantity": 95
        },
        invoice={
            "supplier": "XYZ Technologies",
            "product": "Monitor",
            "quantity": 100,
            "unit_price": 45000
        }
    )

    exception_types = {
        exception["exception_type"]
        for exception in result
    }

    assert "SUPPLIER_MISMATCH" in exception_types
    assert "PRODUCT_MISMATCH" in exception_types
    assert "QUANTITY_MISMATCH" in exception_types
    assert "PRICE_MISMATCH" in exception_types
    assert len(result) == 4