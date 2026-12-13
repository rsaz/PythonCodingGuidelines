"""Exception hierarchy for the inventory package (ERR-03).

Callers can catch ``InventoryError`` broadly or a subclass narrowly.
"""

__all__ = ["InsufficientStockError", "InventoryError", "UnknownProductError"]


class InventoryError(Exception):
    """Base class for every error raised by this package."""


class UnknownProductError(InventoryError, LookupError):
    """Raised when a SKU does not exist in the repository."""

    def __init__(self, sku: str) -> None:
        """Build the error for ``sku``.

        Args:
            sku: The SKU that was looked up.
        """
        super().__init__(f"Unknown SKU {sku!r}: add the product before reserving it")
        self.sku = sku


class InsufficientStockError(InventoryError):
    """Raised when a reservation asks for more units than are in stock."""

    def __init__(self, sku: str, requested: int, available: int) -> None:
        """Build the error with the numbers a caller needs to recover.

        Args:
            sku: The product being reserved.
            requested: Units asked for.
            available: Units currently in stock.
        """
        super().__init__(
            f"Cannot reserve {requested} x {sku!r}: only {available} in stock"
        )
        self.sku = sku
        self.requested = requested
        self.available = available
