from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class LineItem(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    description: str = Field(min_length=1, max_length=500)
    quantity: Decimal = Field(gt=0, allow_inf_nan=False, max_digits=12, decimal_places=4)
    unit_price: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=12, decimal_places=4)
    amount: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=14, decimal_places=2)


class Invoice(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    vendor: str = Field(min_length=1, max_length=300)
    invoice_number: str = Field(min_length=1, max_length=100)
    invoice_date: date
    due_date: date | None = None
    currency: str = Field(pattern=r'^[A-Z]{3}$')
    items: list[LineItem] = Field(min_length=1, max_length=1000)
    subtotal: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=14, decimal_places=2)
    tax: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=14, decimal_places=2)
    total: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=14, decimal_places=2)


class Correction(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    invoice: Invoice
    expected_revision: int = Field(ge=0)
    reason: str = Field(min_length=3, max_length=500)
