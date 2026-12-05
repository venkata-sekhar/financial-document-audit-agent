
from src.document_processing.text_normalizer import normalize_text


def test_unicode_normalization():
    text = "Oﬃce Quantity"
    result = normalize_text(text)

    assert result == "Office Quantity"


def test_extra_spaces():
    text = "PO   Number:    PO-1001"
    result = normalize_text(text)

    assert result == "PO Number: PO-1001"


def test_empty_text():
    assert normalize_text("") == ""


def test_blank_lines():
    text = "Purchase Order\n\n\n\nSupplier"
    result = normalize_text(text)

    assert result == "Purchase Order\n\nSupplier"
