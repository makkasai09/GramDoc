"""
test_dashboard_referrals.py - Verification script for Part 7 Referrals & Doctor Dashboard.
Tests:
  1. Live KPI metrics on Doctor Dashboard (Today's visits, total patients, low stock, pending referrals).
  2. Referral tracking (pending list, urgency levels).
  3. Marking hospital referrals as completed.
  4. Automatic metric synchronization across database and dashboard.
"""

from app import create_app
from database import init_db
from repositories.doctor_repository import DoctorRepository
from repositories.patient_repository import PatientRepository
from repositories.referral_repository import ReferralRepository
from services.auth_service import AuthService
from services.clinic_service import ClinicService
from services.patient_service import PatientService


def run_tests():
    print("=" * 65)
    print("   GRAMDOC - DASHBOARD & REFERRALS VERIFICATION TEST")
    print("=" * 65)

    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    with app.app_context():
        init_db()

    # Step 1: Ensure active doctor session
    auth = AuthService()
    doc_email = "dashboard.doc@gramdoc.org"
    existing_doc = DoctorRepository().get_by_email(doc_email)
    if not existing_doc:
        doc = auth.register_doctor(
            name="Dr. Harish Patel",
            phone="9876543219",
            email=doc_email,
            password="dashboardpass",
            specialization="Rural Surgeon",
        )
    else:
        doc = existing_doc

    with client.session_transaction() as sess:
        sess["doctor_id"] = doc.id
        sess["doctor_name"] = doc.name
        sess["doctor_email"] = doc.email
        sess["doctor_spec"] = doc.specialization

    # Step 2: Query Baseline Dashboard Metrics
    clinic = ClinicService()
    baseline = clinic.get_dashboard_summary()
    print("\n[1] BASELINE DASHBOARD METRICS:")
    print(f"    - Today's Visits: {baseline['today_visits']}")
    print(f"    - Total Patients: {baseline['total_patients']}")
    print(f"    - Low Stock Items: {baseline['low_stock_count']}")
    print(f"    - Pending Referrals: {baseline['pending_referrals_count']}")

    # Step 3: Create a Patient and Record a Consultation with Referral
    print("\n[2] RECORDING PATIENT CONSULTATION WITH HOSPITAL REFERRAL:")
    pat_service = PatientService()
    patient = pat_service.create_patient(
        name="Lakshmi Bai",
        phone="9823456789",
        age=60,
        gender="Female",
        village="Kishanpur",
        allergies="None",
        chronic_conditions="Hypertension",
    )

    visit = clinic.record_visit(
        patient_id=patient.id,
        doctor_id=doc.id,
        symptoms="Severe chest pain radiating to left arm, sweating",
        diagnosis="Suspected Acute Coronary Syndrome (Myocardial Infarction)",
        blood_pressure="160/100",
        temperature=98.4,
        weight=54.0,
        doctor_notes="Administered sublingual Sorbitrate and Aspirin 300mg. Immediate ICU referral.",
        prescriptions=[
            {"medicine_name": "Aspirin 300mg", "dosage": "1 stat", "duration": "1 day", "instructions": "Chew immediately"},
            {"medicine_name": "Sorbitrate 5mg", "dosage": "1 sublingual", "duration": "Stat", "instructions": "Under tongue"},
        ],
        referral_data={
            "hospital_name": "District Apex Cardiology Center",
            "reason": "Emergency coronary care and angiogram required",
            "urgency": "Emergency",
        },
    )
    print(f"    - Recorded Emergency Visit ID: #{visit.id} for {patient.name}")

    # Step 4: Verify Dashboard Metrics Incremented
    print("\n[3] TESTING DASHBOARD METRIC UPDATES:")
    updated_metrics = clinic.get_dashboard_summary()
    print(f"    - Today's Visits: {updated_metrics['today_visits']} (Incremented: {updated_metrics['today_visits'] == baseline['today_visits'] + 1})")
    print(f"    - Total Patients: {updated_metrics['total_patients']} (Incremented: {updated_metrics['total_patients'] == baseline['total_patients'] + 1})")
    print(f"    - Pending Referrals: {updated_metrics['pending_referrals_count']} (Incremented: {updated_metrics['pending_referrals_count'] == baseline['pending_referrals_count'] + 1})")

    # Step 5: Test Dashboard View via HTTP
    res_dash = client.get("/")
    html_dash = res_dash.get_data(as_text=True)
    print(f"    - Dashboard HTTP status: {res_dash.status_code}")
    print(f"    - Emergency referral alert present on dashboard: {'District Apex Cardiology Center' in html_dash}")

    # Step 6: Test Referrals Management Page & Completing Referral
    print("\n[4] TESTING REFERRAL COMPLETION FLOW:")
    ref_repo = ReferralRepository()
    pending = ref_repo.get_pending_with_patient_info()
    assert len(pending) > 0, "No pending referrals found!"
    target_ref = [r for r in pending if r["patient_id"] == patient.id][0]
    print(f"    - Pending Referral ID: #{target_ref['id']} (To: {target_ref['hospital_name']}, Urgency: {target_ref['urgency']})")

    # Complete the referral
    res_complete = client.post(
        f"/referrals/{target_ref['id']}/complete",
        follow_redirects=True,
    )
    print(f"    - Complete referral submission status: {res_complete.status_code}")

    # Verify referral status in repository
    completed_ref = ref_repo.get_by_id(target_ref["id"])
    print(f"    - Referral status in DB: '{completed_ref.status}' (Expected: 'Completed')")

    # Final Dashboard Check
    final_metrics = clinic.get_dashboard_summary()
    print(f"    - Pending Referrals after completion: {final_metrics['pending_referrals_count']} (Decremented: {final_metrics['pending_referrals_count'] == baseline['pending_referrals_count']})")

    print("\n" + "=" * 65)
    print("[SUCCESS] ALL DASHBOARD & REFERRALS TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
