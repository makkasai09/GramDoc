"""
services/clinic_service.py - Clinical operations business logic for GramDoc.
Coordinates consultations, vitals, prescriptions, hospital referrals, and dashboard metrics.
"""

from datetime import date
from models.visit import Visit
from models.prescription import Prescription
from models.referral import Referral
from repositories.visit_repository import VisitRepository
from repositories.patient_repository import PatientRepository
from repositories.referral_repository import ReferralRepository
from repositories.medicine_repository import MedicineRepository
from repositories.appointment_repository import AppointmentRepository


class ClinicService:
    """
    Business service orchestrating consultations, prescriptions, referrals, and clinic metrics.
    """

    def __init__(
        self,
        visit_repo: VisitRepository = None,
        patient_repo: PatientRepository = None,
        referral_repo: ReferralRepository = None,
        medicine_repo: MedicineRepository = None,
        appointment_repo: AppointmentRepository = None,
    ):
        self._visit_repo = visit_repo or VisitRepository()
        self._patient_repo = patient_repo or PatientRepository()
        self._referral_repo = referral_repo or ReferralRepository()
        self._medicine_repo = medicine_repo or MedicineRepository()
        self._appointment_repo = appointment_repo or AppointmentRepository()

    def record_visit(
        self,
        patient_id: int,
        doctor_id: int,
        symptoms: str,
        diagnosis: str,
        visit_date: str | None = None,
        blood_pressure: str = "",
        temperature: float | None = None,
        weight: float | None = None,
        doctor_notes: str = "",
        prescriptions: list[dict] | None = None,
        referral_data: dict | None = None,
    ) -> Visit:
        """
        Records a comprehensive clinical consultation:
          - Validates patient exists
          - Creates and persists Visit record
          - Attaches Prescriptions
          - Optionally creates and persists a Hospital Referral
        """
        patient = self._patient_repo.get_by_id(patient_id)
        if not patient:
            raise ValueError(f"Patient with ID {patient_id} does not exist.")

        visit = Visit(
            id=None,
            patient_id=patient_id,
            doctor_id=doctor_id,
            visit_date=visit_date or date.today().isoformat(),
            symptoms=symptoms,
            diagnosis=diagnosis,
            blood_pressure=blood_pressure,
            temperature=temperature,
            weight=weight,
            doctor_notes=doctor_notes,
        )

        # Attach prescriptions to domain object
        if prescriptions:
            for item in prescriptions:
                med_name = item.get("medicine_name", "").strip()
                if med_name:
                    rx = Prescription(
                        id=None,
                        visit_id=0,  # Will be assigned on repository insert
                        medicine_name=med_name,
                        dosage=item.get("dosage", "").strip(),
                        duration=item.get("duration", "").strip(),
                        instructions=item.get("instructions", "").strip(),
                    )
                    visit.add_prescription(rx)

        # Persist visit and prescriptions
        visit_id = self._visit_repo.add(visit)

        # Handle optional hospital referral
        if referral_data and referral_data.get("hospital_name") and referral_data.get("reason"):
            referral = Referral(
                id=None,
                patient_id=patient_id,
                doctor_id=doctor_id,
                visit_id=visit_id,
                hospital_name=referral_data["hospital_name"],
                reason=referral_data["reason"],
                urgency=referral_data.get("urgency", "Routine"),
                status="Pending",
                referral_date=visit.visit_date,
            )
            self._referral_repo.add(referral)
            visit.set_referral(referral)

        return visit

    def get_patient_history(self, patient_id: int) -> list[Visit]:
        """Fetch entire chronological consultation history for a patient."""
        return self._visit_repo.get_by_patient_id(patient_id)

    def get_visit_details(self, visit_id: int) -> Visit | None:
        """Fetch individual visit record with prescriptions."""
        return self._visit_repo.get_by_id(visit_id)

    def get_pending_referrals(self, doctor_id: int | None = None) -> list[dict]:
        """Fetch all pending hospital referrals joined with patient info."""
        return self._referral_repo.get_pending_with_patient_info(doctor_id=doctor_id)

    def complete_referral(self, referral_id: int) -> bool:
        """Mark a pending referral as completed."""
        return self._referral_repo.update_status(referral_id, "Completed")

    def cancel_referral(self, referral_id: int) -> bool:
        """Mark a pending referral as cancelled."""
        return self._referral_repo.update_status(referral_id, "Cancelled")

    def get_dashboard_summary(self, doctor_id: int | None = None) -> dict:
        """
        Aggregates live clinic metrics for the Doctor's Dashboard:
          - Today's visits
          - Total registered patients (scoped to doctor)
          - Today's active appointments
          - Low stock medicines count & items
          - Pending referrals count & items (scoped to doctor)
        """
        return {
            "today_visits": self._visit_repo.count_today(doctor_id=doctor_id),
            "total_patients": self._patient_repo.count(doctor_id=doctor_id),
            "today_appointments": self._appointment_repo.count_active_today(doctor_id=doctor_id),
            "low_stock_count": self._medicine_repo.count_low_stock(),
            "low_stock_medicines": self._medicine_repo.get_low_stock(),
            "pending_referrals_count": self._referral_repo.count_pending(doctor_id=doctor_id),
            "pending_referrals": self._referral_repo.get_pending_with_patient_info(doctor_id=doctor_id),
        }
