"""
repositories/referral_repository.py - Concrete repository for Referral records.
Demonstrates:
  - INHERITANCE: Inherits from BaseRepository.
  - ABSTRACTION IMPLEMENTATION: Implements hospital referral tracking and status updates.
"""

from models.referral import Referral
from repositories.base_repository import BaseRepository


class ReferralRepository(BaseRepository):
    """
    Handles SQLite database persistence for hospital referral records.
    """

    def _row_to_entity(self, row) -> Referral | None:
        """Reconstruct a Referral entity from database Row."""
        if not row:
            return None
        return Referral(
            id=row["id"],
            patient_id=row["patient_id"],
            doctor_id=row["doctor_id"],
            visit_id=row["visit_id"],
            hospital_name=row["hospital_name"],
            reason=row["reason"],
            urgency=row["urgency"],
            status=row["status"],
            referral_date=row["referral_date"],
            created_at=row["created_at"],
        )

    def add(self, referral: Referral) -> int:
        """Insert a new referral and return generated ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO referrals (
                patient_id, doctor_id, visit_id, hospital_name, reason, urgency, status, referral_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                referral.patient_id,
                referral.doctor_id,
                referral.visit_id,
                referral.hospital_name,
                referral.reason,
                referral.urgency,
                referral.status,
                referral.referral_date,
            ),
        )
        conn.commit()
        ref_id = cursor.lastrowid
        referral.id = ref_id
        conn.close()
        return ref_id

    def get_by_id(self, referral_id: int) -> Referral | None:
        """Fetch referral by ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM referrals WHERE id = ?;", (referral_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_entity(row)

    def get_all(self, doctor_id: int | None = None) -> list[Referral]:
        """Fetch all referrals (optionally scoped to a doctor)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute(
                "SELECT * FROM referrals WHERE doctor_id = ? ORDER BY referral_date DESC, id DESC;",
                (doctor_id,),
            )
        else:
            cursor.execute("SELECT * FROM referrals ORDER BY referral_date DESC, id DESC;")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_entity(r) for r in rows if r]

    def get_pending_with_patient_info(self, doctor_id: int | None = None) -> list[dict]:
        """
        Fetch all pending referrals joined with patient details (name, village, phone).
        Used by the Doctor Dashboard and Referrals overview.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute(
                """
                SELECT 
                    r.id, r.patient_id, r.doctor_id, r.visit_id, r.hospital_name,
                    r.reason, r.urgency, r.status, r.referral_date,
                    p.name AS patient_name, p.village AS patient_village, p.phone AS patient_phone
                FROM referrals r
                JOIN patients p ON r.patient_id = p.id
                WHERE r.status = 'Pending' AND r.doctor_id = ?
                ORDER BY 
                    CASE r.urgency
                        WHEN 'Emergency' THEN 1
                        WHEN 'Urgent' THEN 2
                        ELSE 3
                    END,
                    r.referral_date ASC;
                """,
                (doctor_id,),
            )
        else:
            cursor.execute(
                """
                SELECT 
                    r.id, r.patient_id, r.doctor_id, r.visit_id, r.hospital_name,
                    r.reason, r.urgency, r.status, r.referral_date,
                    p.name AS patient_name, p.village AS patient_village, p.phone AS patient_phone
                FROM referrals r
                JOIN patients p ON r.patient_id = p.id
                WHERE r.status = 'Pending'
                ORDER BY 
                    CASE r.urgency
                        WHEN 'Emergency' THEN 1
                        WHEN 'Urgent' THEN 2
                        ELSE 3
                    END,
                    r.referral_date ASC;
                """
            )
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def count_pending(self, doctor_id: int | None = None) -> int:
        """Count pending hospital referrals for dashboard display."""
        conn = self._get_connection()
        cursor = conn.cursor()
        if doctor_id is not None:
            cursor.execute(
                "SELECT COUNT(*) AS total FROM referrals WHERE status = 'Pending' AND doctor_id = ?;",
                (doctor_id,),
            )
        else:
            cursor.execute("SELECT COUNT(*) AS total FROM referrals WHERE status = 'Pending';")
        res = cursor.fetchone()
        conn.close()
        return res["total"] if res else 0

    def update_status(self, referral_id: int, new_status: str) -> bool:
        """Update referral status (e.g., 'Completed', 'Cancelled')."""
        if new_status not in Referral.VALID_STATUSES:
            raise ValueError(f"Invalid status: {new_status}")
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE referrals SET status = ? WHERE id = ?;",
            (new_status, referral_id),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def update(self, referral: Referral) -> bool:
        """Update complete referral entity."""
        if not referral.id:
            return False
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE referrals
            SET hospital_name = ?, reason = ?, urgency = ?, status = ?
            WHERE id = ?;
            """,
            (
                referral.hospital_name,
                referral.reason,
                referral.urgency,
                referral.status,
                referral.id,
            ),
        )
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0

    def delete(self, referral_id: int) -> bool:
        """Delete a referral record."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM referrals WHERE id = ?;", (referral_id,))
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()
        return rows_affected > 0
