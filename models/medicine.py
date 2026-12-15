"""
models/medicine.py - Medicine entity class for dispensary stock management.
Demonstrates:
  1. ENCAPSULATION: Protects stock counts, threshold rules, and validation logic.
  2. DOMAIN LOGIC: Encapsulates low-stock warnings and safe quantity adjustments.
"""

from datetime import datetime


class Medicine:
    """
    Represents an item in the clinic's medicine dispensary.
    Encapsulates inventory quantity and low-stock threshold logic.
    """

    def __init__(
        self,
        id: int | None,
        name: str,
        category: str = "General",
        unit: str = "Tablets",
        quantity: int = 0,
        min_threshold: int = 20,
        updated_at: str | None = None,
    ):
        # === OOP PILLAR: ENCAPSULATION ===
        self._id = id
        self._name = name.strip() if name else ""
        self._category = category.strip() if category else "General"
        self._unit = unit.strip() if unit else "Tablets"
        self._quantity = max(0, int(quantity))
        self._min_threshold = max(0, int(min_threshold))
        self._updated_at = updated_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # --- Property Getters and Setters ---

    @property
    def id(self) -> int | None:
        return self._id

    @id.setter
    def id(self, value: int):
        self._id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str):
        if not value or not value.strip():
            raise ValueError("Medicine name cannot be empty.")
        self._name = value.strip()

    @property
    def category(self) -> str:
        return self._category

    @category.setter
    def category(self, value: str):
        self._category = value.strip() if value else "General"

    @property
    def unit(self) -> str:
        return self._unit

    @unit.setter
    def unit(self, value: str):
        self._unit = value.strip() if value else "Tablets"

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int):
        val = int(value)
        if val < 0:
            raise ValueError("Quantity cannot be negative.")
        self._quantity = val
        self._updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def min_threshold(self) -> int:
        return self._min_threshold

    @min_threshold.setter
    def min_threshold(self, value: int):
        val = int(value)
        if val < 0:
            raise ValueError("Threshold cannot be negative.")
        self._min_threshold = val

    @property
    def updated_at(self) -> str:
        return self._updated_at

    # --- Domain Business Logic ---

    def is_low_stock(self) -> bool:
        """Returns True if the current inventory is at or below the warning threshold."""
        return self._quantity <= self._min_threshold

    def adjust_stock(self, delta: int) -> int:
        """
        Safely increases or decreases stock by delta amount.
        Prevents stock from dropping below zero.
        """
        new_qty = self._quantity + delta
        if new_qty < 0:
            raise ValueError(f"Cannot dispense {abs(delta)} units. Only {self._quantity} available.")
        self._quantity = new_qty
        self._updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return self._quantity

    def stock_status(self) -> str:
        """Returns human-readable inventory health status."""
        if self._quantity == 0:
            return "Out of Stock"
        if self.is_low_stock():
            return "Low Stock"
        return "Adequate"

    def to_dict(self) -> dict:
        """Return dictionary representation of the medicine item."""
        return {
            "id": self._id,
            "name": self._name,
            "category": self._category,
            "unit": self._unit,
            "quantity": self._quantity,
            "min_threshold": self._min_threshold,
            "is_low_stock": self.is_low_stock(),
            "status": self.stock_status(),
            "updated_at": self._updated_at,
        }

    def __repr__(self) -> str:
        return f"<Medicine id={self._id} name='{self._name}' qty={self._quantity} {self.stock_status()}>"
