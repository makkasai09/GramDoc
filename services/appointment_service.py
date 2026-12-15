"""
services/appointment_service.py - Appointment booking & OPD queue workflow for GramDoc.
Workflow:
  1. Patient books an appointment (Scheduled)
  2. Patient arrives at clinic -> checked in (Arrived)
  3. Doctor fills patient medical details (Visit) -> appointment marked Completed
"""

from datetime import date
from models.appointment import Appointment
from repositories.appointment_repository import AppointmentRepository
from repositories.patient_repository import PatientRepository


class AppointmentService:
    """Business service coordinating appointment booking, check-in, and consultation handoff."""

    def __init__(
        self,
        appointment_repo: AppointmentRepository = None,
        patient_repo: PatientRepository = None,
    ):
        self._repo = appointment_repo or AppointmentRepository()
        self._patient_repo = patient_repo or PatientRepository()

    def book_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        appointment_date: str,
        appointment_time: str,
        reason: str,
        notes: str = "",
    ) -> Appointment:
        patient = self._patient_repo.get_by_id(patient_id)
        if not patient:
            raise ValueError(f"Patient with ID {patient_id} not found.")

        appt_date = (appointment_date or date.today().isoformat()).strip()
        appt_time = (appointment_time or "10:00").strip()

        conflict = self._repo.has_conflict(doctor_id, appt_date, appt_time)
        if conflict:
            raise ValueError(
                f"Slot {appt_time} on {appt_date} is already booked for {conflict['patient_name']}. "
                "Cannot book another patient at the same date and time."
            )

        appt = Appointment(
            id=None,
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_date=appt_date,
            appointment_time=appt_time,
            reason=reason,
            status="Scheduled",
            notes=notes,
        )
        self._repo.add(appt)
        return appt

    def get_appointment(self, appointment_id: int) -> Appointment | None:
        return self._repo.get_by_id(appointment_id)

    def get_doctor_appointments(
        self,
        doctor_id: int | None = None,
        status_filter: str | None = None,
        query: str | None = None,
    ) -> list[dict]:
        return self._repo.get_with_patient_info(
            doctor_id=doctor_id,
            status_filter=status_filter,
            query=query,
        )

    def mark_arrived(self, appointment_id: int) -> bool:
        return self._repo.update_status(appointment_id, "Arrived")

    def mark_completed(self, appointment_id: int, visit_id: int | None = None) -> bool:
        return self._repo.update_status(appointment_id, "Completed", visit_id=visit_id)

    def cancel_appointment(self, appointment_id: int) -> bool:
        return self._repo.update_status(appointment_id, "Cancelled")

    def count_active_today(self, doctor_id: int | None = None) -> int:
        return self._repo.count_active_today(doctor_id=doctor_id)
