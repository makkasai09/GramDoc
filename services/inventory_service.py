"""
services/inventory_service.py - Medicine inventory management business logic for GramDoc.
Coordinates pharmacy catalog, stock level adjustments, and low-stock warnings.
"""

from models.medicine import Medicine
from repositories.medicine_repository import MedicineRepository


class InventoryService:
    """
    Business service managing medicine stock, thresholds, and replenishment.
    """

    def __init__(self, medicine_repo: MedicineRepository = None):
        self._repo = medicine_repo or MedicineRepository()

    def get_all_medicines(self) -> list[Medicine]:
        """Fetch all catalogued medicines."""
        return self._repo.get_all()

    def get_medicine(self, medicine_id: int) -> Medicine | None:
        """Fetch specific medicine by ID."""
        return self._repo.get_by_id(medicine_id)

    def add_medicine(
        self,
        name: str,
        category: str = "General",
        unit: str = "Tablets",
        quantity: int = 0,
        min_threshold: int = 20,
    ) -> Medicine:
        """Add a new medicine to inventory. Prevents duplicate names."""
        name_clean = name.strip()
        if not name_clean:
            raise ValueError("Medicine name cannot be empty.")

        existing = self._repo.get_by_name(name_clean)
        if existing:
            raise ValueError(f"Medicine '{name_clean}' already exists in inventory.")

        medicine = Medicine(
            id=None,
            name=name_clean,
            category=category,
            unit=unit,
            quantity=quantity,
            min_threshold=min_threshold,
        )
        self._repo.add(medicine)
        return medicine

    def update_medicine(
        self,
        medicine_id: int,
        name: str,
        category: str,
        unit: str,
        quantity: int,
        min_threshold: int,
    ) -> Medicine:
        """Update full medicine catalog attributes."""
        med = self._repo.get_by_id(medicine_id)
        if not med:
            raise ValueError(f"Medicine with ID {medicine_id} not found.")

        med.name = name
        med.category = category
        med.unit = unit
        med.quantity = quantity
        med.min_threshold = min_threshold

        self._repo.update(med)
        return med

    def adjust_stock(self, medicine_id: int, delta: int) -> Medicine:
        """
        Increase or decrease stock quantity.
        Uses model logic to ensure stock never drops below zero.
        """
        med = self._repo.get_by_id(medicine_id)
        if not med:
            raise ValueError(f"Medicine with ID {medicine_id} not found.")

        # Let the model calculate and validate new quantity
        med.adjust_stock(delta)
        self._repo.update_quantity(medicine_id, med.quantity)
        return med

    def get_low_stock_medicines(self) -> list[Medicine]:
        """Retrieve items that have reached or dropped below safety threshold."""
        return self._repo.get_low_stock()

    def get_low_stock_count(self) -> int:
        """Count how many items require replenishment."""
        return self._repo.count_low_stock()

    def delete_medicine(self, medicine_id: int) -> bool:
        """Delete medicine from catalog."""
        return self._repo.delete(medicine_id)
