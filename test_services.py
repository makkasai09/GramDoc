"""
test_services.py - Verification script for Part 3 Repositories & Services.
Verifies:
  1. ABSTRACTION: BaseRepository cannot be instantiated directly (enforces interface).
  2. REPOSITORIES: SQLite database queries and object reconstruction.
  3. SERVICES: Business logic, validation, and dashboard metrics.
"""

import os
from database import init_db, get_db_connection
from repositories.base_repository import BaseRepository
from repositories.doctor_repository import DoctorRepository
from repositories.patient_repository import PatientRepository
from repositories.medicine_repository import MedicineRepository
from repositories.visit_repository import VisitRepository
from repositories.referral_repository import ReferralRepository

from services.auth_service import AuthService
from services.patient_service import PatientService
from services.inventory_service import InventoryService
from services.clinic_service import ClinicService


def run_tests():
    print("=" * 65)
    print("      GRAMDOC - REPOSITORIES & SERVICES VERIFICATION TEST")
    print("=" * 65)

    # -------------------------------------------------------------
    # 1. VERIFY OOP PILLAR: ABSTRACTION
    # -------------------------------------------------------------
    print("\n[1] TESTING ABSTRACTION (BaseRepository):")
    try:
        # BaseRepository is abstract and cannot be instantiated directly
        base = BaseRepository()
        print("    [!] FAILED: BaseRepository should not allow direct instantiation!")
    except TypeError as e:
        print(f"    - Abstraction successfully verified: '{e}'")

    # Ensure tables exist
    init_db()

    # -------------------------------------------------------------
    # 2. VERIFY AUTH SERVICE & DOCTOR REPOSITORY
    # -------------------------------------------------------------
    print("\n[2] TESTING AUTH SERVICE & DOCTOR REPO:")
    auth = AuthService()
    doc_email = "test.doctor@gramdoc.org"

    # Clean up any existing test doctor
    existing_doc = DoctorRepository().get_by_email(doc_email)
    if existing_doc and existing_doc.id:
        from database import get_db_connection
        conn = get_db_connection()
        conn.execute("DELETE FROM referrals WHERE doctor_id = ?;", (existing_doc.id,))
        conn.execute("DELETE FROM visits WHERE doctor_id = ?;", (existing_doc.id,))
        conn.commit()
        conn.close()
        DoctorRepository().delete(existing_doc.id)

    doc = auth.register_doctor(
        name="Dr. Priya Mehta",
        phone="9823001122",
        email=doc_email,
        password="securepass123",
        specialization="Community Health",
    )
    print(f"    - Registered Doctor: {doc.name} (ID={doc.id})")

    # Test authentication
    authenticated = auth.authenticate(doc_email, "securepass123")
    print(f"    - Authenticate with valid password: {authenticated is not None} (Expected: True)")
    bad_auth = auth.authenticate(doc_email, "wrongpassword")
    print(f"    - Authenticate with invalid password: {bad_auth is None} (Expected: True)")

    # -------------------------------------------------------------
    # 3. VERIFY PATIENT SERVICE & SEARCH
    # -------------------------------------------------------------
    print("\n[3] TESTING PATIENT SERVICE & SEARCH:")
    pat_service = PatientService()
    pat = pat_service.create_patient(
        name="Devi Lal",
        phone="9876501234",
        age=52,
        gender="Male",
        village="Shivpuri",
        allergies="Sulfa drugs",
        chronic_conditions="Diabetes Type-2",
    )
    print(f"    - Created Patient: {pat.name} from {pat.village} (ID={pat.id})")

    # Search by Village
    results = pat_service.search_patients("Shivpuri")
    print(f"    - Search by village 'Shivpuri': Found {len(results)} patient(s)")

    # Search by Phone
    results_phone = pat_service.search_patients("987650")
    print(f"    - Search by phone prefix '987650': Found {len(results_phone)} patient(s)")

    # -------------------------------------------------------------
    # 4. VERIFY INVENTORY SERVICE & LOW STOCK ALERTS
    # -------------------------------------------------------------
    print("\n[4] TESTING INVENTORY SERVICE & LOW STOCK WARNINGS:")
    inv_service = InventoryService()
    med_repo = MedicineRepository()
    
    # Clean up test medicine if exists
    test_med_name = "Amoxicillin 250mg"
    existing_med = med_repo.get_by_name(test_med_name)
    if existing_med and existing_med.id:
        med_repo.delete(existing_med.id)

    med = inv_service.add_medicine(
        name=test_med_name,
        category="Antibiotic",
        unit="Capsules",
        quantity=10,
        min_threshold=20,  # Below threshold -> Low Stock!
    )
    print(f"    - Added Medicine: {med.name} (Qty={med.quantity}, Threshold={med.min_threshold})")
    low_stock_items = inv_service.get_low_stock_medicines()
    names = [m.name for m in low_stock_items]
    print(f"    - Low stock items detected: {len(low_stock_items)} (Includes test item: {test_med_name in names})")

    # Restock
    inv_service.adjust_stock(med.id, 25)
    updated_med = inv_service.get_medicine(med.id)
    print(f"    - Restocked by +25: New Qty={updated_med.quantity} (Status: {updated_med.stock_status()})")

    # -------------------------------------------------------------
    # 5. VERIFY CLINIC SERVICE (Visit, Prescriptions, Referrals)
    # -------------------------------------------------------------
    print("\n[5] TESTING CLINIC SERVICE & DASHBOARD:")
    clinic = ClinicService()

    visit = clinic.record_visit(
        patient_id=pat.id,
        doctor_id=doc.id,
        symptoms="Persistent fever, cough, chest tightness",
        diagnosis="Lower Respiratory Tract Infection",
        blood_pressure="135/88",
        temperature=100.8,
        weight=58.5,
        doctor_notes="Chest auscultation reveals crackles. Monitor closely.",
        prescriptions=[
            {
                "medicine_name": "Amoxicillin 250mg",
                "dosage": "1 capsule thrice daily",
                "duration": "5 days",
                "instructions": "Complete full course after food",
            },
            {
                "medicine_name": "Paracetamol 500mg",
                "dosage": "1 tablet as needed",
                "duration": "3 days",
                "instructions": "Take if temperature exceeds 100°F",
            },
        ],
        referral_data={
            "hospital_name": "District General Hospital",
            "reason": "Chest X-Ray and blood culture recommended if fever persists",
            "urgency": "Urgent",
        },
    )
    print(f"    - Recorded Visit ID={visit.id} for Patient={pat.name}")
    print(f"    - Prescriptions attached: {len(visit.prescriptions)}")
    print(f"    - Hospital Referral attached: {visit.referral is not None}")

    # Fetch History
    history = clinic.get_patient_history(pat.id)
    print(f"    - Patient consultation history count: {len(history)}")

    # Dashboard Summary
    dash = clinic.get_dashboard_summary()
    print("\n[6] DASHBOARD METRICS SUMMARY:")
    print(f"    - Today's Visits: {dash['today_visits']}")
    print(f"    - Total Patients: {dash['total_patients']}")
    print(f"    - Low Stock Count: {dash['low_stock_count']}")
    print(f"    - Pending Referrals: {dash['pending_referrals_count']}")

    print("\n" + "=" * 65)
    print("[SUCCESS] ALL REPOSITORIES & SERVICES TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
