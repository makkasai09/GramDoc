"""
services/patient_service.py - Patient management business logic for GramDoc.
Coordinates patient registration, demographic updates, and multi-field searching.
"""

from models.patient import Patient
from repositories.patient_repository import PatientRepository


class PatientService:
    """
    Business service managing patient demographics, searches, and profiles.
    """

    def __init__(self, patient_repo: PatientRepository = None):
        self._repo = patient_repo or PatientRepository()

    def create_patient(
        self,
        name: str,
        phone: str,
        age: int,
        gender: str,
        village: str,
        allergies: str = "None",
        chronic_conditions: str = "None",
        doctor_id: int | None = None,
    ) -> Patient:
        """Validates input and creates a new Patient record."""
        if not name or not name.strip():
            raise ValueError("Patient name is required.")
        if not village or not village.strip():
            raise ValueError("Village name is required.")

        patient = Patient(
            id=None,
            name=name,
            phone=phone,
            age=age,
            gender=gender,
            village=village,
            allergies=allergies,
            chronic_conditions=chronic_conditions,
            doctor_id=doctor_id,
        )
        self._repo.add(patient)
        return patient

    def update_patient(
        self,
        patient_id: int,
        name: str,
        phone: str,
        age: int,
        gender: str,
        village: str,
        allergies: str = "None",
        chronic_conditions: str = "None",
    ) -> Patient:
        """Updates demographic details for an existing patient."""
        patient = self._repo.get_by_id(patient_id)
        if not patient:
            raise ValueError(f"Patient with ID {patient_id} not found.")

        patient.name = name
        patient.phone = phone
        patient.age = age
        patient.gender = gender
        patient.village = village
        patient.allergies = allergies
        patient.chronic_conditions = chronic_conditions

        self._repo.update(patient)
        return patient

    def get_patient(self, patient_id: int) -> Patient | None:
        """Retrieve patient details by ID."""
        return self._repo.get_by_id(patient_id)

    def search_patients(self, query: str = "", doctor_id: int | None = None) -> list[Patient]:
        """Search patients by name, village, or phone number (optionally scoped to a doctor)."""
        return self._repo.search(query, doctor_id=doctor_id)

    def get_total_count(self, doctor_id: int | None = None) -> int:
        """Return total patient count for dashboard (optionally scoped to a doctor)."""
        return self._repo.count(doctor_id=doctor_id)

    def delete_patient(self, patient_id: int) -> bool:
        """Remove a patient from the system."""
        return self._repo.delete(patient_id)
