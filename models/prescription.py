"""
models/prescription.py - Prescription line item entity class for GramDoc.
Represents a medicine prescribed during a clinical consultation visit.
"""


class Prescription:
    """
    Represents an individual medicine item prescribed during a consultation.
    Encapsulates medicine dosage, duration, and doctor instructions.
    """

    def __init__(
        self,
        id: int | None,
        visit_id: int,
        medicine_name: str,
        dosage: str,
        duration: str,
        instructions: str = "",
    ):
        # === OOP PILLAR: ENCAPSULATION ===
        self._id = id
        self._visit_id = int(visit_id)
        self._medicine_name = medicine_name.strip() if medicine_name else ""
        self._dosage = dosage.strip() if dosage else ""
        self._duration = duration.strip() if duration else ""
        self._instructions = instructions.strip() if instructions else ""

    # --- Property Getters and Setters ---

    @property
    def id(self) -> int | None:
        return self._id

    @id.setter
    def id(self, value: int):
        self._id = value

    @property
    def visit_id(self) -> int:
        return self._visit_id

    @property
    def medicine_name(self) -> str:
        return self._medicine_name

    @medicine_name.setter
    def medicine_name(self, value: str):
        if not value or not value.strip():
            raise ValueError("Prescription medicine name cannot be empty.")
        self._medicine_name = value.strip()

    @property
    def dosage(self) -> str:
        return self._dosage

    @dosage.setter
    def dosage(self, value: str):
        self._dosage = value.strip() if value else ""

    @property
    def duration(self) -> str:
        return self._duration

    @duration.setter
    def duration(self, value: str):
        self._duration = value.strip() if value else ""

    @property
    def instructions(self) -> str:
        return self._instructions

    @instructions.setter
    def instructions(self, value: str):
        self._instructions = value.strip() if value else ""

    # --- Formatting Helpers ---

    def format_line(self) -> str:
        """Formats the prescription into a single readable clinical direction string."""
        line = f"{self._medicine_name} — {self._dosage} for {self._duration}"
        if self._instructions:
            line += f" ({self._instructions})"
        return line

    def to_dict(self) -> dict:
        """Return dictionary representation of the prescription item."""
        return {
            "id": self._id,
            "visit_id": self._visit_id,
            "medicine_name": self._medicine_name,
            "dosage": self._dosage,
            "duration": self._duration,
            "instructions": self._instructions,
            "formatted": self.format_line(),
        }

    def __repr__(self) -> str:
        return f"<Prescription id={self._id} {self._medicine_name} {self._dosage}>"
