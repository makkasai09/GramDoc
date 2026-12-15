"""
repositories/appointment_repository.py - Concrete repository for Appointment records.
Demonstrates:
  - INHERITANCE: Inherits from BaseRepository.
  - ABSTRACTION IMPLEMENTATION: Implements appointment CRUD, queue queries, and status transitions.
"""

from datetime import date
from models.appointment import Appointment
from repositories.base_repository import BaseRepository


class AppointmentRepository(BaseRepository):
    """
    Handles SQLite database persistence for patient appointment scheduling & queue management.
    """

    def _row_to_entity(self, row) -> Appointment | None:
        if not row:
            return None
        return Appointment(
            id=row["id"],
            patient_id=row["patient_id"],
            doctor_id=row["doctor_id"],
            appointment_date=row["appointment_date"],
            appointment_time=row["appointment_time"],
            reason=row["reason"],
            status=row["status"],
            visit_id=row["visit_id"],
            notes=row["notes"] or "",
            created_at=row["created_at"],
        )

    def add(self, appointment: Appointment) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO appointments (
                patient_id, doctor_id, appointment_date, appointment_time,
                reason, status, visit_id, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                appointment.patient_id,
                appointment.doctor_id,
                appointment.appointment_date,
                appointment.appointment_time,
                appointment.reason,
                appointment.status,
                appointment.visit_id,
                appointment.notes,
            ),
        )
        conn.commit()
        appt_id = cursor.lastrowid
        appointment.id = appt_id
        conn.close()
        return appt_id

    def get_by_id(self, appointment_id: int) -> Appointment | None:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM appointments WHERE id = ?;", (appointment_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_entity(row)

    def get_all(self, doctor_id: int | None = None) -> list[Appointment]:
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute(
                "SELECT * FROM appointments WHERE doctor_id = ? ORDER BY appointment_date DESC, appointment_time ASC;",
                (doctor_id,),
            )
        else:
            cursor.execute("SELECT * FROM appointments ORDER BY appointment_date DESC, appointment_time ASC;")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def get_with_patient_info(
        self,
        doctor_id: int | None = None,
        status_filter: str | None = None,
        query: str | None = None,
    ) -> list[dict]:
        """Fetch appointments joined with patient details for queue display."""
        conn = self._get_connection()
        cursor = conn.cursor()

        clauses = []
        params = []
        if doctor_id is not None:
            clauses.append("a.doctor_id = ?")
            params.append(doctor_id)
        if status_filter and status_filter in Appointment.VALID_STATUSES:
            clauses.append("a.status = ?")
            params.append(status_filter)
        if query and query.strip():
            pattern = f"%{query.strip()}%"
            clauses.append("(p.name LIKE ? OR p.village LIKE ? OR p.phone LIKE ? OR a.reason LIKE ?)")
            params.extend([pattern, pattern, pattern, pattern])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        cursor.execute(
            f"""
            SELECT
                a.id, a.patient_id, a.doctor_id, a.appointment_date, a.appointment_time,
                a.reason, a.status, a.visit_id, a.notes, a.created_at,
                p.name AS patient_name, p.age AS patient_age, p.gender AS patient_gender,
                p.village AS patient_village, p.phone AS patient_phone, p.allergies AS patient_allergies
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            {where_sql}
            ORDER BY
                CASE a.status
                    WHEN 'Arrived' THEN 1
                    WHEN 'Scheduled' THEN 2
                    WHEN 'Completed' THEN 3
                    ELSE 4
                END,
                a.appointment_date ASC,
                a.appointment_time ASC,
                a.id DESC;
            """,
            tuple(params),
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def has_conflict(
        self,
        doctor_id: int,
        appointment_date: str,
        appointment_time: str,
    ) -> dict | None:
        """
        Check if an active (non-cancelled) appointment already exists for this doctor
        at the exact same date and time. Returns the conflicting patient info or None.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT a.id, a.patient_id, p.name AS patient_name
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            WHERE a.doctor_id = ?
              AND a.appointment_date = ?
              AND a.appointment_time = ?
              AND a.status != 'Cancelled'
            LIMIT 1;
            """,
            (doctor_id, appointment_date.strip(), appointment_time.strip()),
        )
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def count_active_today(self, doctor_id: int | None = None) -> int:
        """Count Scheduled + Arrived appointments for today."""
        today_str = date.today().isoformat()
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute(
                """
                SELECT COUNT(*) AS total FROM appointments
                WHERE appointment_date = ? AND doctor_id = ? AND status IN ('Scheduled', 'Arrived');
                """,
                (today_str, doctor_id),
            )
        else:
            cursor.execute(
                """
                SELECT COUNT(*) AS total FROM appointments
                WHERE appointment_date = ? AND status IN ('Scheduled', 'Arrived');
                """,
                (today_str,),
            )
        res = cursor.fetchone()
        conn.close()
        return res["total"] if res else 0

    def update_status(self, appointment_id: int, new_status: str, visit_id: int | None = None) -> bool:
        if new_status not in Appointment.VALID_STATUSES:
            raise ValueError(f"Invalid appointment status: {new_status}")
        conn = self._get_connection()
        cursor = conn.cursor()
        if visit_id is not None:
            cursor.execute(
                "UPDATE appointments SET status = ?, visit_id = ? WHERE id = ?;",
                (new_status, visit_id, appointment_id),
            )
        else:
            cursor.execute(
                "UPDATE appointments SET status = ? WHERE id = ?;",
                (new_status, appointment_id),
            )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def update(self, appointment: Appointment) -> bool:
        if not appointment.id:
            return False
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE appointments
            SET appointment_date = ?, appointment_time = ?, reason = ?,
                status = ?, visit_id = ?, notes = ?
            WHERE id = ?;
            """,
            (
                appointment.appointment_date,
                appointment.appointment_time,
                appointment.reason,
                appointment.status,
                appointment.visit_id,
                appointment.notes,
                appointment.id,
            ),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def delete(self, appointment_id: int) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM appointments WHERE id = ?;", (appointment_id,))
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0
