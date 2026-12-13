"""Storage port and an in-memory adapter.

Shows: ``Protocol`` for interfaces instead of ``IRepository(ABC)`` (TYP-07):
the adapter never inherits from the port, it just has the right shape. The
in-memory adapter doubles as the fake that tests use instead of mocks (TST-06).
"""

from collections.abc import Iterable, Iterator
from typing import Protocol

from inventory.models import Product

__all__ = ["InMemoryProductRepository", "ProductRepository"]


class ProductRepository(Protocol):
    """Anything that can load and store products by SKU."""

    def get(self, sku: str) -> Product | None:
        """Return the product for ``sku``, or ``None`` if it does not exist."""
        ...

    def save(self, product: Product) -> None:
        """Insert or replace ``product``."""
        ...


class InMemoryProductRepository:
    """Dict-backed repository; satisfies ``ProductRepository`` structurally."""

    def __init__(self, products: Iterable[Product] = ()) -> None:
        """Seed the repository.

        Args:
            products: Initial products, keyed by their SKU.
        """
        self._items: dict[str, Product] = {p.sku: p for p in products}

    def get(self, sku: str) -> Product | None:
        """Return the product for ``sku``, or ``None`` if it does not exist."""
        return self._items.get(sku)

    def save(self, product: Product) -> None:
        """Insert or replace ``product``."""
        self._items[product.sku] = product

    def __iter__(self) -> Iterator[Product]:
        """Iterate over stored products in insertion order."""
        return iter(self._items.values())

    def __len__(self) -> int:
        """Return the number of stored products."""
        return len(self._items)
