
from decimal import Decimal, InvalidOperation

from pydantic import BaseModel, Field, field_validator


class FinancialRecord(BaseModel):
    """
    Structured representation of a PO or Invoice record.
    """

    document_number: str = Field(min_length=1)
    supplier: str = Field(min_length=1)
    product: str = Field(min_length=1)

    quantity: int = Field(gt=0)

    unit_price: Decimal = Field(gt=0)
    total_amount: Decimal | None = Field(default=None, gt=0)

    @field_validator("quantity", mode="before")
    @classmethod
    def clean_quantity(cls, value):
        if isinstance(value, str):
            value = value.replace(",", "").strip()

        return int(value)

    @field_validator("unit_price", "total_amount", mode="before")
    @classmethod
    def clean_money_values(cls, value):
        if value is None:
            return None

        if isinstance(value, str):
            value = (
                value.replace("₹", "")
                .replace("Rs.", "")
                .replace("Rs", "")
                .replace(",", "")
                .strip()
            )

        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError):
            raise ValueError("Invalid financial amount")

    @property
    def expected_total(self) -> Decimal:
        """
        Calculate expected total using quantity and unit price.
        """
        return self.quantity * self.unit_price


class GoodsReceiptRecord(BaseModel):
    """
    Structured representation of a Goods Receipt Note.
    """

    document_number: str = Field(min_length=1)
    supplier: str = Field(min_length=1)
    product: str = Field(min_length=1)

    quantity: int = Field(gt=0)

    @field_validator("quantity", mode="before")
    @classmethod
    def clean_quantity(cls, value):
        if isinstance(value, str):
            value = value.replace(",", "").strip()

        return int(value)
