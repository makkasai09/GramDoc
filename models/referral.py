"""
models/referral.py - Hospital referral entity class for GramDoc.
Represents a patient referred to a higher secondary/tertiary hospital.
"""

from datetime import datetime, date


class Referral:
    """
    Represents a patient referral to a higher-level healthcare center.
    Encapsulates hospital name, clinical reason, urgency level, and workflow status.
    """

    VALID_URGENCIES = ["Routine", "Urgent", "Emergency"]
    VALID_STATUSES = ["Pending", "Completed", "Cancelled"]

    def __init__(
        self,
        id: int | None,
        patient_id: int,
        doctor_id: int,
        hospital_name: str,
        reason: str,
        visit_id: int | None = None,
        urgency: str = "Routine",
        status: str = "Pending",
        referral_date: str | None = None,
        created_at: str | None = None,
    ):
        # === OOP PILLAR: ENCAPSULATION ===
        self._id = id
        self._patient_id = int(patient_id)
        self._doctor_id = int(doctor_id)
        self._visit_id = int(visit_id) if visit_id else None
        self._hospital_name = hospital_name.strip() if hospital_name else ""
        self._reason = reason.strip() if reason else ""
        self._urgency = urgency if urgency in self.VALID_URGENCIES else "Routine"
        self._status = status if status in self.VALID_STATUSES else "Pending"
        self._referral_date = referral_date or date.today().isoformat()
        self._created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # --- Property Getters and Setters ---

    @property
    def id(self) -> int | None:
        return self._id

    @id.setter
    def id(self, value: int):
        self._id = value

    @property
    def patient_id(self) -> int:
        return self._patient_id

    @property
    def doctor_id(self) -> int:
        return self._doctor_id

    @property
    def visit_id(self) -> int | None:
        return self._visit_id

    @property
    def hospital_name(self) -> str:
        return self._hospital_name

    @hospital_name.setter
    def hospital_name(self, value: str):
        if not value or not value.strip():
            raise ValueError("Hospital name cannot be empty.")
        self._hospital_name = value.strip()

    @property
    def reason(self) -> str:
        return self._reason

    @reason.setter
    def reason(self, value: str):
        if not value or not value.strip():
            raise ValueError("Referral reason cannot be empty.")
        self._reason = value.strip()

    @property
    def urgency(self) -> str:
        return self._urgency

    @urgency.setter
    def urgency(self, value: str):
        if value not in self.VALID_URGENCIES:
            raise ValueError(f"Urgency must be one of {self.VALID_URGENCIES}")
        self._urgency = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}")
        self._status = value

    @property
    def referral_date(self) -> str:
        return self._referral_date

    @property
    def created_at(self) -> str:
        return self._created_at

    # --- Domain Business Methods ---

    def is_emergency(self) -> bool:
        """Returns True if this is an urgent or emergency hospital referral."""
        return self._urgency in ["Urgent", "Emergency"]

    def is_pending(self) -> bool:
        """Returns True if the referral action is still pending."""
        return self._status == "Pending"

    def mark_completed(self) -> None:
        """Marks referral as completed (patient visited hospital)."""
        self._status = "Completed"

    def to_dict(self) -> dict:
        """Return dictionary representation of the referral."""
        return {
            "id": self._id,
            "patient_id": self._patient_id,
            "doctor_id": self._doctor_id,
            "visit_id": self._visit_id,
            "hospital_name": self._hospital_name,
            "reason": self._reason,
            "urgency": self._urgency,
            "status": self._status,
            "is_emergency": self.is_emergency(),
            "is_pending": self.is_pending(),
            "referral_date": self._referral_date,
            "created_at": self._created_at,
        }

    def __repr__(self) -> str:
        return f"<Referral id={self._id} to='{self._hospital_name}' urgency={self._urgency} status={self._status}>"
