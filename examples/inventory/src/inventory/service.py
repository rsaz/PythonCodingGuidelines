"""Application service: the use cases, with I/O injected (DAT-05).

Shows: dependency injection through a Protocol, PEP 695 generics (TYP-03),
keyword-only flags (STY-09), lazy logging (ERR-06) and ``match`` with
``assert_never`` for exhaustiveness (TYP-09).
"""

import logging
from collections.abc import Callable, Iterable
from dataclasses import replace
from decimal import Decimal
from typing import assert_never

from inventory.errors import InsufficientStockError, UnknownProductError
from inventory.models import Category, Product, Reservation
from inventory.repository import ProductRepository

__all__ = ["InventoryService", "tax_rate", "total_value"]

log = logging.getLogger(__name__)


def tax_rate(category: Category) -> Decimal:
    """Return the sales-tax rate for a category.

    Args:
        category: The product category.

    Returns:
        The rate as a fraction, for example ``Decimal("0.20")`` for 20%.

    Example:
        >>> tax_rate(Category.SERVICE)
        Decimal('0.10')
    """
    match category:
        case Category.HARDWARE | Category.SOFTWARE:
            return Decimal("0.20")
        case Category.SERVICE:
            return Decimal("0.10")
        case _:
            # A new Category member without a case here is a type error.
            assert_never(category)


def total_value[T](items: Iterable[T], *, price: Callable[[T], Decimal]) -> Decimal:
    """Sum ``price(item)`` over ``items``.

    Args:
        items: Anything to value.
        price: Maps one item to its value.

    Returns:
        The total, ``Decimal("0")`` for an empty iterable.

    Example:
        >>> total_value([1, 2, 3], price=lambda n: Decimal(n))
        Decimal('6')
    """
    return sum((price(item) for item in items), start=Decimal(0))


class InventoryService:
    """Reserve and restock products."""

    def __init__(self, repository: ProductRepository) -> None:
        """Create the service.

        Args:
            repository: Where products are loaded from and saved to.
        """
        self._repository = repository

    def reserve(self, sku: str, quantity: int, *, allow_partial: bool = False) -> Reservation:
        """Hold ``quantity`` units of ``sku`` and decrement stock.

        Args:
            sku: Product to reserve.
            quantity: Units wanted; must be positive.
            allow_partial: If true, reserve whatever is in stock instead of
                failing when stock is short.

        Returns:
            The reservation that was made.

        Raises:
            ValueError: If ``quantity`` is not positive.
            UnknownProductError: If ``sku`` does not exist.
            InsufficientStockError: If stock is short and ``allow_partial``
                is false.
        """
        if quantity <= 0:
            msg = f"quantity must be positive, got {quantity}"
            raise ValueError(msg)

        product = self._require(sku)
        granted = min(quantity, product.stock) if allow_partial else quantity
        if granted > product.stock or granted == 0:
            raise InsufficientStockError(sku, quantity, product.stock)

        self._repository.save(replace(product, stock=product.stock - granted))
        log.info("reserved %d x %s (requested %d)", granted, sku, quantity)
        return Reservation(sku=sku, quantity=granted, total=product.unit_price * granted)

    def restock(self, sku: str, quantity: int) -> Product:
        """Add ``quantity`` units to the stock of ``sku``.

        Args:
            sku: Product to restock.
            quantity: Units to add; must be positive.

        Returns:
            The updated product.

        Raises:
            ValueError: If ``quantity`` is not positive.
            UnknownProductError: If ``sku`` does not exist.
        """
        if quantity <= 0:
            msg = f"quantity must be positive, got {quantity}"
            raise ValueError(msg)
        product = self._require(sku)
        updated = replace(product, stock=product.stock + quantity)
        self._repository.save(updated)
        return updated

    def _require(self, sku: str) -> Product:
        if (product := self._repository.get(sku)) is None:
            raise UnknownProductError(sku)
        return product
