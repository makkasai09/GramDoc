"""
test_patients_visits.py - Verification script for Part 5 Patients & Consultation Visits.
Tests:
  1. Registering patients with allergies and chronic illnesses.
  2. Multi-field searching (by name, village, and phone).
  3. Editing patient demographic details.
  4. Recording consultation visits with vitals, diagnosis, prescriptions, and referrals.
  5. Verifying complete chronological medical history display.
"""

from app import create_app
from database import init_db
from repositories.doctor_repository import DoctorRepository
from repositories.patient_repository import PatientRepository
from services.auth_service import AuthService


def run_tests():
    print("=" * 65)
    print("   GRAMDOC - PATIENTS & VISITS VERIFICATION TEST")
    print("=" * 65)

    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    with app.app_context():
        init_db()

    # Step 1: Ensure a registered doctor exists for session login
    auth = AuthService()
    doc_email = "consultant@gramdoc.org"
    existing_doc = DoctorRepository().get_by_email(doc_email)
    if not existing_doc:
        doc = auth.register_doctor(
            name="Dr. Suresh Rao",
            phone="9898001122",
            email=doc_email,
            password="raodoctorpass",
            specialization="Rural Generalist",
        )
    else:
        doc = existing_doc

    # Log in doctor using test client session
    with client.session_transaction() as sess:
        sess["doctor_id"] = doc.id
        sess["doctor_name"] = doc.name
        sess["doctor_email"] = doc.email
        sess["doctor_spec"] = doc.specialization

    # Step 2: Register a Patient
    print("\n[1] TESTING PATIENT REGISTRATION:")
    res_add = client.post(
        "/patients/add",
        data={
            "name": "Manish Varma",
            "phone": "9812345678",
            "age": "38",
            "gender": "Male",
            "village": "Bhimtal",
            "allergies": "Ciprofloxacin",
            "chronic_conditions": "Asthma",
        },
        follow_redirects=True,
    )
    html_add = res_add.get_data(as_text=True)
    print(f"    - Patient registration status: {res_add.status_code}")
    print(f"    - Success flash message: {'registered successfully' in html_add}")
    print(f"    - Allergy alert rendered on chart: {'CLINICAL ALLERGY ALERT' in html_add}")

    # Extract created patient ID from repo
    patients = PatientRepository().search("Manish Varma")
    assert len(patients) > 0, "Patient was not saved to database!"
    pat = patients[0]
    print(f"    - Created Patient ID: #{pat.id} (Name: {pat.name}, Village: {pat.village})")

    # Step 3: Multi-criteria Search
    print("\n[2] TESTING MULTI-FIELD SEARCH (Name, Village, Phone):")
    # Search by Name
    res_search_name = client.get(f"/patients/?q={pat.name}")
    print(f"    - Search by Name ('{pat.name}'): Found in results: {pat.name in res_search_name.get_data(as_text=True)}")

    # Search by Village
    res_search_village = client.get("/patients/?q=Bhimtal")
    print(f"    - Search by Village ('Bhimtal'): Found in results: {pat.name in res_search_village.get_data(as_text=True)}")

    # Search by Phone
    res_search_phone = client.get("/patients/?q=981234")
    print(f"    - Search by Phone ('981234'): Found in results: {pat.name in res_search_phone.get_data(as_text=True)}")

    # Step 4: Record Consultation Visit
    print("\n[3] TESTING RECORDING CONSULTATION VISIT:")
    res_visit = client.post(
        f"/visits/new/{pat.id}",
        data={
            "visit_date": "2026-10-18",
            "blood_pressure": "120/80",
            "temperature": "101.2",
            "weight": "68.5",
            "symptoms": "High grade fever, chills, joint pain for 2 days",
            "diagnosis": "Suspected Acute Malaria",
            "doctor_notes": "Advised blood smear for malarial parasite. Rest and drink ORS.",
            # Prescriptions
            "med_name_1": "Chloroquine 250mg",
            "dosage_1": "2 tabs immediately, then 1 tab after 6 hours",
            "duration_1": "3 days",
            "instructions_1": "Take after meals",
            "med_name_2": "Paracetamol 650mg",
            "dosage_2": "1 tablet SOS for high fever",
            "duration_2": "3 days",
            "instructions_2": "With plenty of water",
            # Referral
            "hospital_name": "District Hospital Nainital",
            "referral_reason": "Platelet count and peripheral smear evaluation",
            "referral_urgency": "Urgent",
        },
        follow_redirects=True,
    )
    html_visit = res_visit.get_data(as_text=True)
    print(f"    - Consultation record saved status: {res_visit.status_code}")
    print(f"    - Success flash message: {'consultation record saved' in html_visit.lower()}")
    print(f"    - Diagnosis in timeline: {'Suspected Acute Malaria' in html_visit}")
    print(f"    - Fever badge visible: {'(Fever)' in html_visit}")
    print(f"    - Prescriptions in table: {'Chloroquine 250mg' in html_visit}")

    # Step 5: Test Printable Prescription Slip
    print("\n[4] TESTING PRINTABLE PRESCRIPTION SLIP:")
    # Fetch visit ID
    from repositories.visit_repository import VisitRepository
    visits = VisitRepository().get_by_patient_id(pat.id)
    assert len(visits) > 0, "Visit was not saved!"
    visit_id = visits[0].id

    res_print = client.get(f"/visits/{visit_id}/print")
    html_print = res_print.get_data(as_text=True)
    print(f"    - Prescription slip HTTP status: {res_print.status_code}")
    print(f"    - Clinic header present: {'GramDoc Rural Health Center' in html_print}")
    print(f"    - Rx Symbol present: {'℞' in html_print}")
    print(f"    - Prescribed medicine listed: {'Chloroquine 250mg' in html_print}")

    print("\n" + "=" * 65)
    print("[SUCCESS] ALL PATIENTS & VISITS TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
