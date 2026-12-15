"""
repositories/doctor_repository.py - Concrete repository for Doctor entities.
Demonstrates:
  - INHERITANCE: Inherits from BaseRepository.
  - ABSTRACTION IMPLEMENTATION: Implements all abstract data access methods for SQLite.
"""

from models.doctor import Doctor
from repositories.base_repository import BaseRepository


class DoctorRepository(BaseRepository):
    """
    Handles SQLite database persistence for Doctor entities.
    Converts between database rows and Doctor domain objects.
    """

    def _row_to_entity(self, row) -> Doctor | None:
        """Helper to reconstruct a Doctor OOP model from a database Row."""
        if not row:
            return None
        return Doctor(
            id=row["id"],
            name=row["name"],
            phone=row["phone"],
            email=row["email"],
            password_hash=row["password_hash"],
            specialization=row["specialization"],
            created_at=row["created_at"],
        )

    def add(self, doctor: Doctor) -> int:
        """Insert a new doctor into the database."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO doctors (name, phone, email, password_hash, specialization)
            VALUES (?, ?, ?, ?, ?);
            """,
            (
                doctor.name,
                doctor.phone,
                doctor.email,
                doctor.password_hash,
                doctor.specialization,
            ),
        )
        conn.commit()
        doctor_id = cursor.lastrowid
        doctor.id = doctor_id
        conn.close()
        return doctor_id

    def get_by_id(self, doctor_id: int) -> Doctor | None:
        """Fetch a doctor by primary key ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM doctors WHERE id = ?;", (doctor_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_entity(row)

    def get_by_email(self, email: str) -> Doctor | None:
        """Fetch a doctor by unique email address (used for login)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM doctors WHERE LOWER(email) = LOWER(?);", (email.strip(),))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_entity(row)

    def get_all(self) -> list[Doctor]:
        """Fetch all registered doctors."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM doctors ORDER BY name ASC;")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def update(self, doctor: Doctor) -> bool:
        """Update doctor's profile details."""
        if not doctor.id:
            return False
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE doctors
            SET name = ?, phone = ?, email = ?, specialization = ?, password_hash = ?
            WHERE id = ?;
            """,
            (
                doctor.name,
                doctor.phone,
                doctor.email,
                doctor.specialization,
                doctor.password_hash,
                doctor.id,
            ),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def delete(self, doctor_id: int) -> bool:
        """Delete doctor account."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM doctors WHERE id = ?;", (doctor_id,))
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0
