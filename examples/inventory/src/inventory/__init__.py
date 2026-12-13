"""Inventory: a small, fully typed example package for the guidelines.

The public API is everything re-exported here (DAT-06).
"""

from inventory.errors import InsufficientStockError, InventoryError, UnknownProductError
from inventory.models import Category, Product, Reservation
from inventory.repository import InMemoryProductRepository, ProductRepository
from inventory.service import InventoryService, tax_rate, total_value

__all__ = [
    "Category",
    "InMemoryProductRepository",
    "InsufficientStockError",
    "InventoryError",
    "InventoryService",
    "Product",
    "ProductRepository",
    "Reservation",
    "UnknownProductError",
    "tax_rate",
    "total_value",
]
