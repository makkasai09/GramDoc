"""
models/person.py - Base class for human entities in GramDoc.
Demonstrates:
  1. ENCAPSULATION: Private/protected attributes with validated property getters/setters.
  2. INHERITANCE ROOT: Superclass for Doctor and Patient.
  3. POLYMORPHISM INTERFACE: Declares get_summary() to be overridden by subclasses.
"""

from datetime import datetime


class Person:
    """
    Base class representing any person in the healthcare system.
    Encapsulates core demographic data: id, name, phone, created_at.
    """

    def __init__(self, id: int | None, name: str, phone: str, created_at: str | None = None):
        # === OOP PILLAR: ENCAPSULATION ===
        # Using protected attributes (prefixed with an underscore)
        # to prevent direct uncontrolled external modification.
        self._id = id
        self._name = name.strip() if name else ""
        self._phone = phone.strip() if phone else ""
        self._created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # --- Property Getters and Setters (Encapsulation with Data Validation) ---

    @property
    def id(self) -> int | None:
        """Getter for person ID."""
        return self._id

    @id.setter
    def id(self, value: int):
        """Setter for person ID."""
        self._id = value

    @property
    def name(self) -> str:
        """Getter for person full name."""
        return self._name

    @name.setter
    def name(self, value: str):
        """Setter for name with validation rule."""
        if not value or not value.strip():
            raise ValueError("Name cannot be empty.")
        self._name = value.strip()

    @property
    def phone(self) -> str:
        """Getter for contact phone number."""
        return self._phone

    @phone.setter
    def phone(self, value: str):
        """Setter for phone with validation rule."""
        if not value or not value.strip():
            raise ValueError("Phone number cannot be empty.")
        self._phone = value.strip()

    @property
    def created_at(self) -> str:
        """Getter for record creation timestamp."""
        return self._created_at

    # === OOP PILLAR: POLYMORPHISM ===
    # Subclasses (Doctor and Patient) will provide their own custom implementation
    # of get_summary(). This is a polymorphic method.
    def get_summary(self) -> str:
        """
        Return a summary description of the person.
        Designed to be overridden by Doctor and Patient subclasses.
        """
        return f"Person: {self._name} (Phone: {self._phone})"

    def display_info(self) -> dict:
        """Return base demographic dictionary representation."""
        return {
            "id": self._id,
            "name": self._name,
            "phone": self._phone,
            "created_at": self._created_at,
        }

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self._id} name='{self._name}'>"
