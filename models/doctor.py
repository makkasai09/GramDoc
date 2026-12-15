"""
models/doctor.py - Doctor entity class for GramDoc.
Demonstrates:
  1. INHERITANCE: Inherits from base class Person.
  2. ENCAPSULATION: Protects medical specialization and secure password hashing.
  3. POLYMORPHISM: Overrides get_summary() and display_info() with doctor-specific behavior.
"""

from werkzeug.security import generate_password_hash, check_password_hash
from models.person import Person


# === OOP PILLAR: INHERITANCE ===
# Doctor derives common personal attributes from Person (id, name, phone, created_at)
class Doctor(Person):
    """
    Represents a registered medical practitioner in GramDoc.
    Inherits from Person and extends it with professional credentials and authentication.
    """

    def __init__(
        self,
        id: int | None,
        name: str,
        phone: str,
        email: str,
        password_hash: str = "",
        specialization: str = "General Physician",
        created_at: str | None = None,
    ):
        # Call the parent class (Person) constructor using super()
        super().__init__(id=id, name=name, phone=phone, created_at=created_at)

        # === OOP PILLAR: ENCAPSULATION ===
        # Doctor-specific protected attributes
        self._email = email.strip().lower() if email else ""
        self._password_hash = password_hash
        self._specialization = specialization.strip() if specialization else "General Physician"

    # --- Property Getters and Setters ---

    @property
    def email(self) -> str:
        """Getter for doctor's email."""
        return self._email

    @email.setter
    def email(self, value: str):
        """Setter for doctor's email."""
        if not value or "@" not in value:
            raise ValueError("Invalid email address.")
        self._email = value.strip().lower()

    @property
    def specialization(self) -> str:
        """Getter for medical specialization."""
        return self._specialization

    @specialization.setter
    def specialization(self, value: str):
        """Setter for medical specialization."""
        self._specialization = value.strip() if value else "General Physician"

    @property
    def password_hash(self) -> str:
        """Getter for hashed password (never stores raw plain password)."""
        return self._password_hash

    def set_password(self, plain_password: str) -> None:
        """Encrypts and stores a password using secure one-way cryptographic hashing."""
        if not plain_password or len(plain_password) < 4:
            raise ValueError("Password must be at least 4 characters long.")
        self._password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password: str) -> bool:
        """Verifies if the provided plain password matches the stored cryptographic hash."""
        if not self._password_hash or not plain_password:
            return False
        return check_password_hash(self._password_hash, plain_password)

    # === OOP PILLAR: POLYMORPHISM ===
    # Overriding get_summary() from Person to return Doctor-specific clinical info
    def get_summary(self) -> str:
        """Polymorphic implementation: returns clinical summary for a Doctor."""
        return f"Dr. {self._name} ({self._specialization}) | Email: {self._email} | Phone: {self._phone}"

    # Overriding display_info() to include doctor credentials
    def display_info(self) -> dict:
        """Return doctor dictionary including base info plus professional fields."""
        info = super().display_info()
        info.update({
            "email": self._email,
            "specialization": self._specialization,
            "role": "Doctor",
        })
        return info
