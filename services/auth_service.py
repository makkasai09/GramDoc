"""
services/auth_service.py - Authentication business logic for GramDoc.
Coordinates doctor registration, input validation, and secure credential checking.
"""

from models.doctor import Doctor
from repositories.doctor_repository import DoctorRepository


class AuthService:
    """
    Business service managing Doctor accounts and authentication flows.
    """

    def __init__(self, doctor_repo: DoctorRepository = None):
        self._repo = doctor_repo or DoctorRepository()

    def register_doctor(
        self,
        name: str,
        phone: str,
        email: str,
        password: str,
        specialization: str = "General Physician",
    ) -> Doctor:
        """
        Validates input, hashes password, and creates a new doctor record.
        Raises ValueError if inputs are invalid or email already exists.
        """
        email_clean = email.strip().lower() if email else ""
        if not email_clean or "@" not in email_clean:
            raise ValueError("A valid email address is required.")

        if not password or len(password) < 4:
            raise ValueError("Password must be at least 4 characters long.")

        if not name or not name.strip():
            raise ValueError("Doctor name cannot be empty.")

        # Check for duplicate email
        existing = self._repo.get_by_email(email_clean)
        if existing:
            raise ValueError(f"An account with email '{email_clean}' already exists.")

        doctor = Doctor(
            id=None,
            name=name,
            phone=phone,
            email=email_clean,
            specialization=specialization,
        )
        doctor.set_password(password)
        self._repo.add(doctor)
        return doctor

    def authenticate(self, email: str, plain_password: str) -> Doctor | None:
        """
        Verifies doctor credentials.
        Returns Doctor object on successful verification, or None if invalid.
        """
        if not email or not plain_password:
            return None

        doctor = self._repo.get_by_email(email.strip().lower())
        if not doctor:
            return None

        if doctor.check_password(plain_password):
            return doctor
        return None

    def get_doctor_by_id(self, doctor_id: int) -> Doctor | None:
        """Retrieve doctor profile by ID."""
        return self._repo.get_by_id(doctor_id)

    def update_doctor_profile(
        self,
        doctor_id: int,
        name: str,
        phone: str,
        specialization: str,
        new_password: str = None,
    ) -> Doctor:
        """
        Updates profile details for an existing doctor.
        """
        doctor = self._repo.get_by_id(doctor_id)
        if not doctor:
            raise ValueError("Doctor account not found.")

        name_clean = name.strip() if name else ""
        if not name_clean:
            raise ValueError("Doctor name cannot be empty.")

        doctor.name = name_clean
        doctor.phone = phone.strip() if phone else ""
        doctor.specialization = specialization.strip() if specialization else "General Physician"

        if new_password and new_password.strip():
            if len(new_password.strip()) < 4:
                raise ValueError("New password must be at least 4 characters long.")
            doctor.set_password(new_password.strip())

        self._repo.update(doctor)
        return doctor
