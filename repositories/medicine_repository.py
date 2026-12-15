"""
repositories/medicine_repository.py - Concrete repository for Medicine inventory.
Demonstrates:
  - INHERITANCE: Inherits from BaseRepository.
  - ABSTRACTION IMPLEMENTATION: Implements stock queries and low-stock detection.
"""

from models.medicine import Medicine
from repositories.base_repository import BaseRepository


class MedicineRepository(BaseRepository):
    """
    Handles SQLite database persistence for dispensary Medicine inventory.
    """

    def _row_to_entity(self, row) -> Medicine | None:
        """Helper to reconstruct a Medicine OOP model from a database Row."""
        if not row:
            return None
        return Medicine(
            id=row["id"],
            name=row["name"],
            category=row["category"],
            unit=row["unit"],
            quantity=row["quantity"],
            min_threshold=row["min_threshold"],
            updated_at=row["updated_at"],
        )

    def add(self, medicine: Medicine) -> int:
        """Insert a new medicine into the inventory."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO medicines (name, category, unit, quantity, min_threshold)
            VALUES (?, ?, ?, ?, ?);
            """,
            (
                medicine.name,
                medicine.category,
                medicine.unit,
                medicine.quantity,
                medicine.min_threshold,
            ),
        )
        conn.commit()
        med_id = cursor.lastrowid
        medicine.id = med_id
        conn.close()
        return med_id

    def get_by_id(self, medicine_id: int) -> Medicine | None:
        """Retrieve medicine by ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM medicines WHERE id = ?;", (medicine_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_entity(row)

    def get_by_name(self, name: str) -> Medicine | None:
        """Retrieve medicine by exact name."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM medicines WHERE LOWER(name) = LOWER(?);", (name.strip(),))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_entity(row)

    def get_all(self) -> list[Medicine]:
        """Retrieve all medicines alphabetically."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM medicines ORDER BY name ASC;")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def get_low_stock(self) -> list[Medicine]:
        """
        Retrieve all medicines where quantity is less than or equal to min_threshold.
        Essential for dashboard low-stock warnings in rural clinics.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM medicines
            WHERE quantity <= min_threshold
            ORDER BY quantity ASC;
            """
        )
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def count_low_stock(self) -> int:
        """Count how many medicine items are low in stock."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS total FROM medicines WHERE quantity <= min_threshold;")
        res = cursor.fetchone()
        conn.close()
        return res["total"] if res else 0

    def update_quantity(self, medicine_id: int, new_quantity: int) -> bool:
        """Update just the stock quantity of a medicine item."""
        if new_quantity < 0:
            raise ValueError("Quantity cannot be negative.")
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE medicines
            SET quantity = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?;
            """,
            (new_quantity, medicine_id),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def update(self, medicine: Medicine) -> bool:
        """Update full medicine catalog details."""
        if not medicine.id:
            return False
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE medicines
            SET name = ?, category = ?, unit = ?, quantity = ?, min_threshold = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?;
            """,
            (
                medicine.name,
                medicine.category,
                medicine.unit,
                medicine.quantity,
                medicine.min_threshold,
                medicine.id,
            ),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def delete(self, medicine_id: int) -> bool:
        """Remove medicine item from inventory."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM medicines WHERE id = ?;", (medicine_id,))
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0
