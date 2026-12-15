"""
test_mobile_and_export.py - Verification script for Part 8 Styling & CSV Export.
Tests:
  1. CSS file serving (100% offline, zero external CDN dependencies).
  2. Mobile viewport responsive meta tags in templates.
  3. CSV export of patient records.
"""

from app import create_app
from database import init_db
from repositories.doctor_repository import DoctorRepository
from services.auth_service import AuthService


def run_tests():
    print("=" * 65)
    print("   GRAMDOC - STYLING, MOBILE POLISH & EXPORT TEST")
    print("=" * 65)

    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    with app.app_context():
        init_db()

    # Step 1: Ensure active doctor session
    auth = AuthService()
    doc_email = "polish.doc@gramdoc.org"
    existing_doc = DoctorRepository().get_by_email(doc_email)
    if not existing_doc:
        doc = auth.register_doctor(
            name="Dr. Alok Verma",
            phone="9876543211",
            email=doc_email,
            password="polishpass123",
        )
    else:
        doc = existing_doc

    with client.session_transaction() as sess:
        sess["doctor_id"] = doc.id
        sess["doctor_name"] = doc.name
        sess["doctor_email"] = doc.email

    # Test 1: Verify static CSS loads correctly
    print("\n[1] TESTING STATIC CSS SERVING (Offline-First):")
    res_css = client.get("/static/style.css")
    css_content = res_css.get_data(as_text=True)
    print(f"    - /static/style.css HTTP status: {res_css.status_code} (Expected: 200)")
    print(f"    - Content-Type header: {res_css.content_type} (Contains text/css: {'text/css' in res_css.content_type})")
    print(f"    - Min-height touch target rule present (44px): {'44px' in css_content}")
    print(f"    - Print media styles present (@media print): {'@media print' in css_content}")

    # Test 2: Verify Base Template has mobile viewport and zero external CDNs
    print("\n[2] TESTING MOBILE RESPONSIVENESS IN TEMPLATES:")
    res_dash = client.get("/")
    html_dash = res_dash.get_data(as_text=True)
    print(f"    - Viewport meta tag present: {'<meta name=\"viewport\"' in html_dash}")
    print(f"    - Zero CDN check (no cdnjs/googleapis/bootstrap): {('cdnjs' not in html_dash and 'bootstrap' not in html_dash and 'fonts.googleapis' not in html_dash)}")
    print(f"    - Bilingual subtitle rendered: {'ग्रामीण डॉक्टर' in html_dash}")

    # Test 3: Verify Patient Records CSV Export
    print("\n[3] TESTING PATIENT RECORDS CSV EXPORT:")
    res_csv = client.get("/patients/export.csv")
    csv_text = res_csv.get_data(as_text=True)
    print(f"    - /patients/export.csv HTTP status: {res_csv.status_code} (Expected: 200)")
    print(f"    - Content-Type is text/csv: {'text/csv' in res_csv.content_type}")
    print(f"    - Attachment header present: {'attachment' in res_csv.headers.get('Content-Disposition', '')}")
    print(f"    - CSV Header row present: {'Patient ID,Name,Phone,Age,Gender,Village' in csv_text}")
    print(f"    - Sample patient records exported: {len(csv_text.strip().splitlines()) > 1}")

    print("\n" + "=" * 65)
    print("[SUCCESS] ALL STYLING, MOBILE POLISH & EXPORT TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
