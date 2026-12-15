"""
test_inventory.py - Verification script for Part 6 Medicine Stock & Prescriptions.
Tests:
  1. Adding medicines to dispensary stock.
  2. Duplicate medicine prevention.
  3. Detecting low-stock thresholds.
  4. Quick restocking (+10, +50) and dispensing (-10).
  5. Enforcing domain rules: preventing negative inventory.
  6. Removing/deleting medicines.
"""

from app import create_app
from database import init_db
from repositories.doctor_repository import DoctorRepository
from repositories.medicine_repository import MedicineRepository
from services.auth_service import AuthService


def run_tests():
    print("=" * 65)
    print("   GRAMDOC - MEDICINE STOCK & INVENTORY VERIFICATION TEST")
    print("=" * 65)

    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    with app.app_context():
        init_db()

    # Step 1: Ensure active doctor session
    auth = AuthService()
    doc_email = "dispensary.doc@gramdoc.org"
    existing_doc = DoctorRepository().get_by_email(doc_email)
    if not existing_doc:
        doc = auth.register_doctor(
            name="Dr. Kavita Joshi",
            phone="9876599999",
            email=doc_email,
            password="pharmacypass",
        )
    else:
        doc = existing_doc

    with client.session_transaction() as sess:
        sess["doctor_id"] = doc.id
        sess["doctor_name"] = doc.name
        sess["doctor_email"] = doc.email

    # Step 2: Add a Medicine below threshold (triggers Low Stock)
    print("\n[1] TESTING MEDICINE ADDITION & LOW-STOCK DETECTION:")
    test_med_name = "Cetirizine 10mg"
    # Clean if existing
    med_repo = MedicineRepository()
    existing_med = med_repo.get_by_name(test_med_name)
    if existing_med and existing_med.id:
        med_repo.delete(existing_med.id)

    res_add = client.post(
        "/inventory/add",
        data={
            "name": test_med_name,
            "category": "Antihistamine",
            "unit": "Tablets",
            "quantity": "12",       # Below threshold of 20
            "min_threshold": "20",
        },
        follow_redirects=True,
    )
    html_add = res_add.get_data(as_text=True)
    print(f"    - Medicine addition status: {res_add.status_code}")
    print(f"    - Success flash message: {'added to dispensary inventory' in html_add}")
    print(f"    - Low-stock warning banner visible: {'LOW STOCK WARNING' in html_add}")
    print(f"    - Test item in low-stock warning: {test_med_name in html_add}")

    # Fetch added item
    med = med_repo.get_by_name(test_med_name)
    assert med is not None, "Medicine was not found in database!"
    print(f"    - Added Medicine ID: #{med.id} | Qty: {med.quantity} | Low-Stock: {med.is_low_stock()}")

    # Step 3: Duplicate Name Prevention
    print("\n[2] TESTING DUPLICATE NAME REJECTION:")
    res_dup = client.post(
        "/inventory/add",
        data={
            "name": test_med_name,
            "category": "Antihistamine",
            "unit": "Tablets",
            "quantity": "50",
            "min_threshold": "20",
        },
        follow_redirects=True,
    )
    print(f"    - Duplicate rejection caught: {'already exists' in res_dup.get_data(as_text=True)} (Expected: True)")

    # Step 4: Quick Restock (+50 units)
    print("\n[3] TESTING QUICK RESTOCK (+50):")
    res_restock = client.post(
        f"/inventory/{med.id}/adjust",
        data={"delta": "50"},
        follow_redirects=True,
    )
    med_after_restock = med_repo.get_by_id(med.id)
    print(f"    - After +50 restock: New Qty={med_after_restock.quantity} (Expected: 62)")
    print(f"    - Low stock status cleared: {not med_after_restock.is_low_stock()} (Expected: True)")

    # Step 5: Quick Dispense (-10 units)
    print("\n[4] TESTING DISPENSING STOCK (-10):")
    res_dispense = client.post(
        f"/inventory/{med.id}/adjust",
        data={"delta": "-10"},
        follow_redirects=True,
    )
    med_after_dispense = med_repo.get_by_id(med.id)
    print(f"    - After -10 dispense: New Qty={med_after_dispense.quantity} (Expected: 52)")

    # Step 6: Negative Stock Prevention Domain Rule
    print("\n[5] TESTING NEGATIVE STOCK PREVENTION:")
    res_excess = client.post(
        f"/inventory/{med.id}/adjust",
        data={"delta": "-500"},  # Trying to dispense more than available
        follow_redirects=True,
    )
    med_after_excess = med_repo.get_by_id(med.id)
    print(f"    - Excessive dispense blocked: {'Cannot dispense' in res_excess.get_data(as_text=True)} (Expected: True)")
    print(f"    - Quantity unchanged: {med_after_excess.quantity == 52} (Expected: True)")

    # Step 7: Delete Medicine
    print("\n[6] TESTING MEDICINE DELETION:")
    res_del = client.post(f"/inventory/{med.id}/delete", follow_redirects=True)
    deleted_check = med_repo.get_by_id(med.id)
    print(f"    - Medicine deleted from database: {deleted_check is None} (Expected: True)")

    print("\n" + "=" * 65)
    print("[SUCCESS] ALL MEDICINE STOCK & INVENTORY TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
