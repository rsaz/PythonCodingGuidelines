"""Tests for inventory.models."""

from decimal import Decimal

import pytest

from inventory import Category, Product


@pytest.mark.parametrize("sku", ["key-001", "KEY001", "KEYS-001", ""])
def test_product_rejects_malformed_sku(sku: str) -> None:
    with pytest.raises(ValueError, match=r"expected format 'ABC-123'"):
        Product(sku=sku, name="x", category=Category.HARDWARE, unit_price=Decimal(1))


def test_product_is_immutable() -> None:
    product = Product(sku="KEY-001", name="x", category=Category.HARDWARE, unit_price=Decimal(1))

    with pytest.raises(AttributeError):
        product.stock = 5  # type: ignore[misc]  # asserting frozen=True at runtime
