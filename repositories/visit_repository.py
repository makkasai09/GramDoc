"""
repositories/visit_repository.py - Concrete repository for Visit & Prescription records.
Demonstrates:
  - INHERITANCE: Inherits from BaseRepository.
  - ABSTRACTION IMPLEMENTATION: Implements clinical consultation persistence and prescriptions.
"""

from datetime import date
from models.visit import Visit
from models.prescription import Prescription
from repositories.base_repository import BaseRepository


class VisitRepository(BaseRepository):
    """
    Handles SQLite database persistence for Visit consultations and associated Prescriptions.
    """

    def _row_to_entity(self, row) -> Visit | None:
        """Reconstruct a Visit entity from database Row."""
        if not row:
            return None
        return Visit(
            id=row["id"],
            patient_id=row["patient_id"],
            doctor_id=row["doctor_id"],
            visit_date=row["visit_date"],
            symptoms=row["symptoms"],
            diagnosis=row["diagnosis"],
            blood_pressure=row["blood_pressure"] or "",
            temperature=row["temperature"],
            weight=row["weight"],
            doctor_notes=row["doctor_notes"] or "",
            created_at=row["created_at"],
        )

    def add(self, visit: Visit) -> int:
        """Insert a new clinical consultation visit and return generated ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO visits (
                patient_id, doctor_id, visit_date, blood_pressure,
                temperature, weight, symptoms, diagnosis, doctor_notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                visit.patient_id,
                visit.doctor_id,
                visit.visit_date,
                visit.blood_pressure,
                visit.temperature,
                visit.weight,
                visit.symptoms,
                visit.diagnosis,
                visit.doctor_notes,
            ),
        )
        conn.commit()
        visit_id = cursor.lastrowid
        visit.id = visit_id

        # Insert any attached prescriptions
        for rx in visit.prescriptions:
            cursor.execute(
                """
                INSERT INTO prescriptions (visit_id, medicine_name, dosage, duration, instructions)
                VALUES (?, ?, ?, ?, ?);
                """,
                (visit_id, rx.medicine_name, rx.dosage, rx.duration, rx.instructions),
            )
            rx.id = cursor.lastrowid

        conn.commit()
        conn.close()
        return visit_id

    def add_prescription(self, visit_id: int, rx: Prescription) -> int:
        """Add an individual prescription item to an existing visit."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO prescriptions (visit_id, medicine_name, dosage, duration, instructions)
            VALUES (?, ?, ?, ?, ?);
            """,
            (visit_id, rx.medicine_name, rx.dosage, rx.duration, rx.instructions),
        )
        conn.commit()
        rx_id = cursor.lastrowid
        rx.id = rx_id
        conn.close()
        return rx_id

    def get_prescriptions_for_visit(self, visit_id: int) -> list[Prescription]:
        """Fetch all prescribed medicines for a particular consultation."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM prescriptions WHERE visit_id = ? ORDER BY id ASC;",
            (visit_id,),
        )
        rows = cursor.fetchall()
        conn.close()
        return [
            Prescription(
                id=r["id"],
                visit_id=r["visit_id"],
                medicine_name=r["medicine_name"],
                dosage=r["dosage"],
                duration=r["duration"],
                instructions=r["instructions"] or "",
            )
            for r in rows
        ]

    def get_by_id(self, visit_id: int) -> Visit | None:
        """Fetch a visit and automatically attach its prescriptions."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM visits WHERE id = ?;", (visit_id,))
        row = cursor.fetchone()
        conn.close()

        visit = self._row_to_entity(row)
        if visit:
            # Populate prescriptions aggregation
            prescriptions = self.get_prescriptions_for_visit(visit_id)
            for rx in prescriptions:
                visit.add_prescription(rx)
        return visit

    def get_by_patient_id(self, patient_id: int) -> list[Visit]:
        """Fetch complete consultation history for a patient (newest first)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM visits
            WHERE patient_id = ?
            ORDER BY visit_date DESC, id DESC;
            """,
            (patient_id,),
        )
        rows = cursor.fetchall()
        conn.close()

        visits = []
        for r in rows:
            v = self._row_to_entity(r)
            if v and v.id:
                for rx in self.get_prescriptions_for_visit(v.id):
                    v.add_prescription(rx)
                visits.append(v)
        return visits

    def get_all(self) -> list[Visit]:
        """Fetch all visits across the clinic."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM visits ORDER BY visit_date DESC, id DESC;")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def count_today(self, doctor_id: int | None = None) -> int:
        """Count how many patient visits occurred today (optionally scoped to a doctor)."""
        today_str = date.today().isoformat()
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute(
                "SELECT COUNT(*) AS total FROM visits WHERE visit_date = ? AND doctor_id = ?;",
                (today_str, doctor_id),
            )
        else:
            cursor.execute("SELECT COUNT(*) AS total FROM visits WHERE visit_date = ?;", (today_str,))
        res = cursor.fetchone()
        conn.close()
        return res["total"] if res else 0

    def update(self, visit: Visit) -> bool:
        """Update a visit record."""
        if not visit.id:
            return False
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE visits
            SET symptoms = ?, diagnosis = ?, blood_pressure = ?,
                temperature = ?, weight = ?, doctor_notes = ?
            WHERE id = ?;
            """,
            (
                visit.symptoms,
                visit.diagnosis,
                visit.blood_pressure,
                visit.temperature,
                visit.weight,
                visit.doctor_notes,
                visit.id,
            ),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def delete(self, visit_id: int) -> bool:
        """Delete a visit (cascades to prescriptions)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM visits WHERE id = ?;", (visit_id,))
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0
