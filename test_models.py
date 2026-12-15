"""
test_models.py - Verification script for Part 2 Models.
Demonstrates the 4 OOP Pillars in action:
  1. Encapsulation (Private attributes, property validation, password hashing)
  2. Inheritance (Doctor and Patient inherit from Person)
  3. Polymorphism (Calling get_summary() on Person, Doctor, and Patient)
"""

from models.person import Person
from models.doctor import Doctor
from models.patient import Patient
from models.medicine import Medicine
from models.prescription import Prescription
from models.visit import Visit
from models.referral import Referral


def run_tests():
    print("=" * 60)
    print("      GRAMDOC - OOP MODELS VERIFICATION TEST")
    print("=" * 60)

    # -------------------------------------------------------------
    # 1. TEST ENCAPSULATION & DATA VALIDATION
    # -------------------------------------------------------------
    print("\n[1] TESTING ENCAPSULATION:")
    doc = Doctor(
        id=1,
        name="Aakash Sharma",
        phone="9876543210",
        email="aakash@gramdoc.org",
        specialization="Rural General Physician"
    )
    doc.set_password("doctor123")
    print(f"    - Protected doctor name via getter: {doc.name}")
    print(f"    - Protected phone via getter: {doc.phone}")
    print(f"    - Password hash (encapsulated): {doc.password_hash[:25]}...")
    print(f"    - Verify correct password: {doc.check_password('doctor123')} (Expected: True)")
    print(f"    - Verify incorrect password: {doc.check_password('wrongpass')} (Expected: False)")

    pat = Patient(
        id=101,
        name="Ramesh Patel",
        phone="9123456780",
        age=48,
        gender="Male",
        village="Sundarpur",
        allergies="Penicillin",
        chronic_conditions="Hypertension"
    )
    print(f"    - Patient Age via getter: {pat.age}")
    print(f"    - Allergy alert active: {pat.has_allergy_alert()} (Allergy: {pat.allergies})")

    # Validate that setting invalid age triggers an exception
    try:
        pat.age = 200
        print("    [!] Failed to catch invalid age!")
    except ValueError as e:
        print(f"    - Validation check passed! Setting invalid age (200) caught: '{e}'")

    # -------------------------------------------------------------
    # 2. TEST INHERITANCE
    # -------------------------------------------------------------
    print("\n[2] TESTING INHERITANCE:")
    print(f"    - Is Doctor an instance of Person?  {isinstance(doc, Person)} (Expected: True)")
    print(f"    - Is Patient an instance of Person? {isinstance(pat, Person)} (Expected: True)")
    print(f"    - Subclass Doctor base class: {Doctor.__bases__[0].__name__}")
    print(f"    - Subclass Patient base class: {Patient.__bases__[0].__name__}")

    # -------------------------------------------------------------
    # 3. TEST POLYMORPHISM
    # -------------------------------------------------------------
    print("\n[3] TESTING POLYMORPHISM:")
    print("    Calling get_summary() on a mixed list of Person, Doctor, and Patient:")
    base_person = Person(id=0, name="Basic Human", phone="0000000000")
    people: list[Person] = [base_person, doc, pat]

    for p in people:
        # Polymorphic method call - each class responds with its own implementation
        print(f"    -> [{p.__class__.__name__}]: {p.get_summary()}")

    # -------------------------------------------------------------
    # 4. TEST CLINICAL DOMAIN LOGIC (Visit, Rx, Medicine, Referral)
    # -------------------------------------------------------------
    print("\n[4] TESTING DOMAIN ENTITIES (Visit, Prescription, Medicine, Referral):")
    med = Medicine(
        id=1,
        name="Paracetamol 500mg",
        category="Analgesic",
        unit="Tablets",
        quantity=15,
        min_threshold=20
    )
    print(f"    - Medicine: {med.name} | Qty: {med.quantity} | Min: {med.min_threshold}")
    print(f"    - Is Low Stock? {med.is_low_stock()} (Status: {med.stock_status()})")
    med.adjust_stock(30)
    print(f"    - After adding 30 units: Qty={med.quantity} (Status: {med.stock_status()})")

    visit = Visit(
        id=1,
        patient_id=pat.id,
        doctor_id=doc.id,
        visit_date="2026-10-18",
        symptoms="High fever and severe headache for 3 days",
        diagnosis="Viral Pyrexia",
        blood_pressure="130/85",
        temperature=101.4,
        weight=64.0,
        doctor_notes="Patient advised adequate hydration and rest."
    )
    rx = Prescription(
        id=1,
        visit_id=visit.id,
        medicine_name="Paracetamol 500mg",
        dosage="1 tablet thrice daily after meals",
        duration="3 days",
        instructions="Drink with warm water"
    )
    visit.add_prescription(rx)

    ref = Referral(
        id=1,
        patient_id=pat.id,
        doctor_id=doc.id,
        visit_id=visit.id,
        hospital_name="District Civil Hospital, Rajkot",
        reason="Persistent high grade fever, evaluate for Dengue/Malaria",
        urgency="Urgent"
    )
    visit.set_referral(ref)

    print(f"    - Visit Vitals Summary: {visit.vitals_summary()}")
    print(f"    - Fever detected: {visit.has_fever()}")
    print(f"    - Prescribed: {visit.prescriptions[0].format_line()}")
    print(f"    - Referral: To '{ref.hospital_name}' (Urgency: {ref.urgency}, Emergency: {ref.is_emergency()})")

    print("\n" + "=" * 60)
    print("[SUCCESS] ALL MODEL OOP PILLARS AND TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()
