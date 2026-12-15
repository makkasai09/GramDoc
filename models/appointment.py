"""
models/appointment.py - Appointment entity class for GramDoc.
Manages patient appointment booking, check-in arrival, and consultation completion.
"""

from datetime import date


class Appointment:
    """
    Represents a scheduled clinic appointment for a patient with a doctor.
    Lifecycle: Scheduled -> Arrived -> Completed (or Cancelled).
    """

    VALID_STATUSES = ("Scheduled", "Arrived", "Completed", "Cancelled")

    def __init__(
        self,
        id: int | None,
        patient_id: int,
        doctor_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        status: str = "Scheduled",
        visit_id: int | None = None,
        notes: str = "",
        created_at: str | None = None,
    ):
        if not reason or not reason.strip():
            raise ValueError("Reason for appointment is required.")
        if not appointment_date or not appointment_date.strip():
            raise ValueError("Appointment date is required.")
        if not appointment_time or not appointment_time.strip():
            raise ValueError("Appointment time is required.")

        self.id = id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.appointment_date = appointment_date.strip()
        self.appointment_time = appointment_time.strip()
        self.reason = reason.strip()
        self.status = status
        self.visit_id = visit_id
        self.notes = notes.strip() if notes else ""
        self.created_at = created_at

    @property
    def status(self) -> str:
        """Getter for appointment status."""
        return self._status

    @status.setter
    def status(self, value: str):
        """Setter validating appointment lifecycle status."""
        clean = value.strip() if value else "Scheduled"
        if clean not in self.VALID_STATUSES:
            raise ValueError(f"Invalid appointment status: '{clean}'. Must be one of {self.VALID_STATUSES}.")
        self._status = clean

    def is_today(self) -> bool:
        """Return True if appointment is scheduled for today."""
        return self.appointment_date == date.today().isoformat()

    def can_start_visit(self) -> bool:
        """Return True if medical details can be filled for this appointment."""
        return self._status in ("Scheduled", "Arrived")
