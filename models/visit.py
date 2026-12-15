"""
models/visit.py - Clinical visit entity class for GramDoc.
Represents a doctor-patient consultation, including vitals, symptoms, diagnosis, and notes.
"""

from datetime import datetime, date
from models.prescription import Prescription
from models.referral import Referral


class Visit:
    """
    Represents a single clinical consultation between a Doctor and a Patient.
    Encapsulates vital signs (BP, temperature, weight), symptoms, diagnosis, and clinical notes.
    """

    def __init__(
        self,
        id: int | None,
        patient_id: int,
        doctor_id: int,
        visit_date: str | None,
        symptoms: str,
        diagnosis: str,
        blood_pressure: str = "",
        temperature: float | None = None,
        weight: float | None = None,
        doctor_notes: str = "",
        created_at: str | None = None,
    ):
        # === OOP PILLAR: ENCAPSULATION ===
        self._id = id
        self._patient_id = int(patient_id)
        self._doctor_id = int(doctor_id)
        self._visit_date = visit_date or date.today().isoformat()
        self._symptoms = symptoms.strip() if symptoms else ""
        self._diagnosis = diagnosis.strip() if diagnosis else ""
        self._blood_pressure = blood_pressure.strip() if blood_pressure else ""
        self._temperature = float(temperature) if temperature is not None and str(temperature).strip() else None
        self._weight = float(weight) if weight is not None and str(weight).strip() else None
        self._doctor_notes = doctor_notes.strip() if doctor_notes else ""
        self._created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Object associations (aggregation)
        self._prescriptions: list[Prescription] = []
        self._referral: Referral | None = None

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
    def visit_date(self) -> str:
        return self._visit_date

    @visit_date.setter
    def visit_date(self, value: str):
        self._visit_date = value

    @property
    def symptoms(self) -> str:
        return self._symptoms

    @symptoms.setter
    def symptoms(self, value: str):
        if not value or not value.strip():
            raise ValueError("Symptoms cannot be empty.")
        self._symptoms = value.strip()

    @property
    def diagnosis(self) -> str:
        return self._diagnosis

    @diagnosis.setter
    def diagnosis(self, value: str):
        if not value or not value.strip():
            raise ValueError("Diagnosis cannot be empty.")
        self._diagnosis = value.strip()

    @property
    def blood_pressure(self) -> str:
        return self._blood_pressure

    @blood_pressure.setter
    def blood_pressure(self, value: str):
        self._blood_pressure = value.strip() if value else ""

    @property
    def temperature(self) -> float | None:
        return self._temperature

    @temperature.setter
    def temperature(self, value: float | None):
        self._temperature = float(value) if value is not None else None

    @property
    def weight(self) -> float | None:
        return self._weight

    @weight.setter
    def weight(self, value: float | None):
        self._weight = float(value) if value is not None else None

    @property
    def doctor_notes(self) -> str:
        return self._doctor_notes

    @doctor_notes.setter
    def doctor_notes(self, value: str):
        self._doctor_notes = value.strip() if value else ""

    @property
    def created_at(self) -> str:
        return self._created_at

    @property
    def prescriptions(self) -> list[Prescription]:
        return self._prescriptions

    @property
    def referral(self) -> Referral | None:
        return self._referral

    # --- Association Helpers ---

    def add_prescription(self, prescription: Prescription) -> None:
        """Adds a prescribed medication line item to this visit."""
        self._prescriptions.append(prescription)

    def set_referral(self, referral: Referral) -> None:
        """Attaches a hospital referral to this visit."""
        self._referral = referral

    # --- Formatting & Clinical Logic ---

    def vitals_summary(self) -> str:
        """Returns a formatted one-line clinical vitals reading."""
        parts = []
        if self._blood_pressure:
            parts.append(f"BP: {self._blood_pressure} mmHg")
        if self._temperature is not None:
            parts.append(f"Temp: {self._temperature}°F")
        if self._weight is not None:
            parts.append(f"Weight: {self._weight} kg")
        return " | ".join(parts) if parts else "No vitals recorded"

    def has_fever(self) -> bool:
        """Returns True if recorded body temperature indicates fever (>99.5°F)."""
        return self._temperature is not None and self._temperature > 99.5

    def to_dict(self) -> dict:
        """Return dictionary representation of the clinical visit."""
        return {
            "id": self._id,
            "patient_id": self._patient_id,
            "doctor_id": self._doctor_id,
            "visit_date": self._visit_date,
            "blood_pressure": self._blood_pressure,
            "temperature": self._temperature,
            "weight": self._weight,
            "symptoms": self._symptoms,
            "diagnosis": self._diagnosis,
            "doctor_notes": self._doctor_notes,
            "vitals_summary": self.vitals_summary(),
            "has_fever": self.has_fever(),
            "prescriptions": [p.to_dict() for p in self._prescriptions],
            "referral": self._referral.to_dict() if self._referral else None,
            "created_at": self._created_at,
        }

    def __repr__(self) -> str:
        return f"<Visit id={self._id} patient={self._patient_id} date='{self._visit_date}' diag='{self._diagnosis}'>"
