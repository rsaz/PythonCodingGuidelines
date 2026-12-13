"""Domain models for the inventory example.

Shows: frozen slotted dataclasses (DAT-01), StrEnum for closed sets (DAT-04),
Decimal for money (DAT-08), validation in ``__post_init__`` with actionable
messages (ERR-04) and ``Final`` constants (STY-03).
"""

import re
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import Final

__all__ = ["SKU_PATTERN", "Category", "Product", "Reservation"]

SKU_PATTERN: Final = re.compile(r"^[A-Z]{3}-\d{3}$")


class Category(StrEnum):
    """Closed set of product categories."""

    HARDWARE = "hardware"
    SOFTWARE = "software"
    SERVICE = "service"


@dataclass(frozen=True, slots=True, kw_only=True)
class Product:
    """A sellable product with its current stock level.

    Attributes:
        sku: Stock-keeping unit in the form ``ABC-123``.
        name: Human-readable product name.
        category: Product category.
        unit_price: Price per unit in the store currency.
        stock: Units currently available.

    Example:
        >>> Product(sku="KEY-001", name="Keyboard", category=Category.HARDWARE,
        ...         unit_price=Decimal("49.90"), stock=3).stock
        3
    """

    sku: str
    name: str
    category: Category
    unit_price: Decimal
    stock: int = 0

    def __post_init__(self) -> None:
        """Reject invalid field values with messages that say how to fix them."""
        if not SKU_PATTERN.fullmatch(self.sku):
            msg = f"Invalid SKU {self.sku!r}: expected format 'ABC-123'"
            raise ValueError(msg)
        if self.unit_price < 0:
            msg = f"unit_price must be >= 0, got {self.unit_price}"
            raise ValueError(msg)
        if self.stock < 0:
            msg = f"stock must be >= 0, got {self.stock}"
            raise ValueError(msg)


@dataclass(frozen=True, slots=True, kw_only=True)
class Reservation:
    """A confirmed hold on some units of a product.

    Attributes:
        sku: The reserved product.
        quantity: Number of units held.
        total: ``quantity * unit_price`` at the time of reservation.
    """

    sku: str
    quantity: int
    total: Decimal
