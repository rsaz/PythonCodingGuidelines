"""Shared fixtures. Fakes, not mocks (TST-06)."""

from decimal import Decimal

import pytest

from inventory import Category, InMemoryProductRepository, InventoryService, Product


@pytest.fixture
def keyboard() -> Product:
    """A product with a little stock."""
    return Product(
        sku="KEY-001",
        name="Keyboard",
        category=Category.HARDWARE,
        unit_price=Decimal("49.90"),
        stock=3,
    )


@pytest.fixture
def repository(keyboard: Product) -> InMemoryProductRepository:
    """An in-memory repository seeded with ``keyboard``."""
    return InMemoryProductRepository([keyboard])


@pytest.fixture
def service(repository: InMemoryProductRepository) -> InventoryService:
    """The service under test, wired to the in-memory fake."""
    return InventoryService(repository)
