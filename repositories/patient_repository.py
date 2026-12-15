"""
repositories/patient_repository.py - Concrete repository for Patient entities.
Demonstrates:
  - INHERITANCE: Inherits from BaseRepository.
  - ABSTRACTION IMPLEMENTATION: Implements CRUD and multi-field search (name, village, phone).
"""

from models.patient import Patient
from repositories.base_repository import BaseRepository


class PatientRepository(BaseRepository):
    """
    Handles SQLite database persistence and search queries for Patient entities.
    """

    def _row_to_entity(self, row) -> Patient | None:
        """Helper to reconstruct a Patient OOP model from a database Row."""
        if not row:
            return None
        return Patient(
            id=row["id"],
            name=row["name"],
            phone=row["phone"],
            age=row["age"],
            gender=row["gender"],
            village=row["village"],
            allergies=row["allergies"],
            chronic_conditions=row["chronic_conditions"],
            created_at=row["created_at"],
            doctor_id=row["doctor_id"] if "doctor_id" in row.keys() else None,
        )

    def add(self, patient: Patient) -> int:
        """Insert a new patient and return the generated patient ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO patients (doctor_id, name, phone, age, gender, village, allergies, chronic_conditions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                patient.doctor_id,
                patient.name,
                patient.phone,
                patient.age,
                patient.gender,
                patient.village,
                patient.allergies,
                patient.chronic_conditions,
            ),
        )
        conn.commit()
        patient_id = cursor.lastrowid
        patient.id = patient_id
        conn.close()
        return patient_id

    def get_by_id(self, patient_id: int) -> Patient | None:
        """Retrieve a patient by ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE id = ?;", (patient_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_entity(row)

    def get_all(self, doctor_id: int | None = None) -> list[Patient]:
        """Retrieve all patients (optionally scoped to a doctor) sorted by newest first."""
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute("SELECT * FROM patients WHERE doctor_id = ? ORDER BY id DESC;", (doctor_id,))
        else:
            cursor.execute("SELECT * FROM patients ORDER BY id DESC;")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def search(self, query: str, doctor_id: int | None = None) -> list[Patient]:
        """
        Search patients by matching against name, village, or phone number.
        Crucial for rural clinics where a doctor remembers a village or phone.
        """
        if not query or not query.strip():
            return self.get_all(doctor_id=doctor_id)

        pattern = f"%{query.strip()}%"
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute(
                """
                SELECT * FROM patients
                WHERE doctor_id = ? AND (name LIKE ? OR village LIKE ? OR phone LIKE ?)
                ORDER BY name ASC;
                """,
                (doctor_id, pattern, pattern, pattern),
            )
        else:
            cursor.execute(
                """
                SELECT * FROM patients
                WHERE name LIKE ? OR village LIKE ? OR phone LIKE ?
                ORDER BY name ASC;
                """,
                (pattern, pattern, pattern),
            )
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def count(self, doctor_id: int | None = None) -> int:
        """Return total number of registered patients (optionally scoped to a doctor)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute("SELECT COUNT(*) AS total FROM patients WHERE doctor_id = ?;", (doctor_id,))
        else:
            cursor.execute("SELECT COUNT(*) AS total FROM patients;")
        result = cursor.fetchone()
        conn.close()
        return result["total"] if result else 0

    def update(self, patient: Patient) -> bool:
        """Update existing patient's details."""
        if not patient.id:
            return False
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE patients
            SET name = ?, phone = ?, age = ?, gender = ?, village = ?,
                allergies = ?, chronic_conditions = ?
            WHERE id = ?;
            """,
            (
                patient.name,
                patient.phone,
                patient.age,
                patient.gender,
                patient.village,
                patient.allergies,
                patient.chronic_conditions,
                patient.id,
            ),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def delete(self, patient_id: int) -> bool:
        """Delete patient and cascade delete associated visits."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM patients WHERE id = ?;", (patient_id,))
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0
