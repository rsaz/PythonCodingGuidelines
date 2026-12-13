"""Tests for inventory.service. Arrange / Act / Assert, one behaviour each (TST-02)."""

from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from inventory import (
    Category,
    InMemoryProductRepository,
    InsufficientStockError,
    InventoryService,
    Product,
    UnknownProductError,
    tax_rate,
    total_value,
)


def test_reserve_decrements_stock_and_prices_the_reservation(
    service: InventoryService, repository: InMemoryProductRepository
) -> None:
    # Act
    reservation = service.reserve("KEY-001", 2)

    # Assert
    assert reservation.quantity == 2
    assert reservation.total == Decimal("99.80")
    stored = repository.get("KEY-001")
    assert stored is not None
    assert stored.stock == 1


def test_reserve_fails_when_stock_insufficient(service: InventoryService) -> None:
    with pytest.raises(InsufficientStockError, match=r"only 3 in stock") as exc_info:
        service.reserve("KEY-001", 5)

    assert exc_info.value.available == 3


def test_reserve_partial_grants_what_is_available(service: InventoryService) -> None:
    reservation = service.reserve("KEY-001", 5, allow_partial=True)

    assert reservation.quantity == 3


def test_reserve_unknown_sku_raises(service: InventoryService) -> None:
    with pytest.raises(UnknownProductError, match=r"Unknown SKU 'NOP-404'"):
        service.reserve("NOP-404", 1)


@pytest.mark.parametrize("quantity", [0, -1])
def test_reserve_rejects_non_positive_quantity(service: InventoryService, quantity: int) -> None:
    with pytest.raises(ValueError, match=r"quantity must be positive"):
        service.reserve("KEY-001", quantity)


def test_restock_adds_units(service: InventoryService) -> None:
    updated = service.restock("KEY-001", 10)

    assert updated.stock == 13


@pytest.mark.parametrize(
    ("category", "expected"),
    [
        (Category.HARDWARE, Decimal("0.20")),
        (Category.SOFTWARE, Decimal("0.20")),
        (Category.SERVICE, Decimal("0.10")),
    ],
)
def test_tax_rate_per_category(category: Category, expected: Decimal) -> None:
    assert tax_rate(category) == expected


@given(stock=st.integers(min_value=0, max_value=1_000), wanted=st.integers(1, 1_000))
def test_reserve_never_drives_stock_negative(stock: int, wanted: int) -> None:
    """Property (TST-04): whatever happens, stock stays >= 0."""
    product = Product(
        sku="PRP-001",
        name="Property",
        category=Category.SERVICE,
        unit_price=Decimal(1),
        stock=stock,
    )
    repository = InMemoryProductRepository([product])

    try:
        InventoryService(repository).reserve("PRP-001", wanted, allow_partial=True)
    except InsufficientStockError:
        assert stock == 0

    stored = repository.get("PRP-001")
    assert stored is not None
    assert stored.stock >= 0


def test_total_value_of_empty_iterable_is_zero() -> None:
    assert total_value([], price=lambda _: Decimal(1)) == 0
