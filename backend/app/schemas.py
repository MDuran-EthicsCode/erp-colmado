from decimal import Decimal as DecimalType
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

RequiredText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]
Int32 = Annotated[int, Field(ge=-2147483648, le=2147483647, strict=True)]
Money = Annotated[DecimalType, Field(max_digits=18, decimal_places=4, allow_inf_nan=False)]


class RecordBase(BaseModel):
    model_config = ConfigDict(extra='forbid')

    product_name: RequiredText
    stock: Int32
    price: Money


class RecordCreate(RecordBase):
    """Payload used to create a product."""


class RecordUpdate(RecordBase):
    """Full replacement payload used to update a product."""


class RecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    stock: int
    price: DecimalType
