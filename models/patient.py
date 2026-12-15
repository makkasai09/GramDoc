"""
models/patient.py - Patient entity class for GramDoc.
Demonstrates:
  1. INHERITANCE: Inherits from base class Person.
  2. ENCAPSULATION: Protects clinical profile (age validation, village, allergies, chronic conditions).
  3. POLYMORPHISM: Overrides get_summary() and display_info() with patient-specific behavior.
"""

from models.person import Person


# === OOP PILLAR: INHERITANCE ===
# Patient derives common personal attributes from Person (id, name, phone, created_at)
class Patient(Person):
    """
    Represents a patient registered at the rural clinic.
    Inherits from Person and extends it with age, gender, village, and medical history.
    """

    def __init__(
        self,
        id: int | None,
        name: str,
        phone: str,
        age: int,
        gender: str,
        village: str,
        allergies: str = "None",
        chronic_conditions: str = "None",
        created_at: str | None = None,
        doctor_id: int | None = None,
    ):
        # Call the parent class (Person) constructor using super()
        super().__init__(id=id, name=name, phone=phone, created_at=created_at)

        # === OOP PILLAR: ENCAPSULATION ===
        # Patient-specific protected attributes with initial validation
        self.age = age  # Uses setter for validation
        self._gender = gender.strip() if gender else "Other"
        self._village = village.strip() if village else ""
        self._allergies = allergies.strip() if allergies else "None"
        self._chronic_conditions = chronic_conditions.strip() if chronic_conditions else "None"
        self._doctor_id = doctor_id

    @property
    def doctor_id(self) -> int | None:
        """Getter for owning doctor ID."""
        return self._doctor_id

    @doctor_id.setter
    def doctor_id(self, value: int | None):
        """Setter for owning doctor ID."""
        self._doctor_id = value

    # --- Property Getters and Setters ---

    @property
    def age(self) -> int:
        """Getter for patient's age."""
        return self._age

    @age.setter
    def age(self, value: int):
        """Setter for age with validation (must be realistic positive integer)."""
        try:
            val = int(value)
            if val < 0 or val > 130:
                raise ValueError("Age must be between 0 and 130.")
            self._age = val
        except (TypeError, ValueError) as err:
            raise ValueError(f"Invalid age provided: {err}")

    @property
    def gender(self) -> str:
        """Getter for patient gender."""
        return self._gender

    @gender.setter
    def gender(self, value: str):
        """Setter for patient gender."""
        self._gender = value.strip() if value else "Other"

    @property
    def village(self) -> str:
        """Getter for patient's village / residence."""
        return self._village

    @village.setter
    def village(self, value: str):
        """Setter for village with validation."""
        if not value or not value.strip():
            raise ValueError("Village name cannot be empty.")
        self._village = value.strip()

    @property
    def allergies(self) -> str:
        """Getter for known allergies."""
        return self._allergies

    @allergies.setter
    def allergies(self, value: str):
        """Setter for known allergies."""
        self._allergies = value.strip() if value else "None"

    @property
    def chronic_conditions(self) -> str:
        """Getter for ongoing chronic conditions (e.g. Hypertension, Diabetes)."""
        return self._chronic_conditions

    @chronic_conditions.setter
    def chronic_conditions(self, value: str):
        """Setter for chronic conditions."""
        self._chronic_conditions = value.strip() if value else "None"

    # --- Clinical Helper Methods ---

    def has_allergy_alert(self) -> bool:
        """Returns True if the patient has any known active allergy recorded."""
        return bool(self._allergies and self._allergies.lower() not in ["none", "nil", "n/a", "no", ""])

    def has_chronic_condition(self) -> bool:
        """Returns True if the patient has an active chronic illness."""
        return bool(self._chronic_conditions and self._chronic_conditions.lower() not in ["none", "nil", "n/a", "no", ""])

    # === OOP PILLAR: POLYMORPHISM ===
    # Overriding get_summary() from Person to return Patient-specific clinical info
    def get_summary(self) -> str:
        """Polymorphic implementation: returns clinical summary for a Patient."""
        return (
            f"Patient: {self._name} ({self._age}y / {self._gender}) | "
            f"Village: {self._village} | Phone: {self._phone}"
        )

    # Overriding display_info() to include complete patient chart details
    def display_info(self) -> dict:
        """Return patient dictionary including base info plus medical history."""
        info = super().display_info()
        info.update({
            "age": self._age,
            "gender": self._gender,
            "village": self._village,
            "allergies": self._allergies,
            "chronic_conditions": self._chronic_conditions,
            "allergy_alert": self.has_allergy_alert(),
            "role": "Patient",
        })
        return info
