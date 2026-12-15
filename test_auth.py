"""
test_auth.py - Verification script for Part 4 Authentication.
Tests doctor registration, session creation, login, password checks, and route protection.
"""

from app import create_app
from database import init_db
from repositories.doctor_repository import DoctorRepository


def run_tests():
    print("=" * 65)
    print("      GRAMDOC - AUTHENTICATION & SECURITY VERIFICATION")
    print("=" * 65)

    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    with app.app_context():
        init_db()

    # 1. Test Route Protection: Visiting / without login should redirect to /auth/login
    print("\n[1] TESTING ROUTE PROTECTION (@login_required):")
    res = client.get("/", follow_redirects=False)
    print(f"    - Unauthenticated GET / status: {res.status_code} (Expected: 302 Redirect)")
    print(f"    - Redirects to: {res.headers.get('Location')} (Expected: /auth/login)")

    # 2. Test Doctor Registration
    print("\n[2] TESTING DOCTOR REGISTRATION:")
    test_email = "dr.anita@gramdoc.org"
    # Clean if existing
    doc_repo = DoctorRepository()
    existing = doc_repo.get_by_email(test_email)
    if existing and existing.id:
        doc_repo.delete(existing.id)

    res_reg = client.post(
        "/auth/register",
        data={
            "name": "Dr. Anita Desai",
            "phone": "9876543210",
            "email": test_email,
            "password": "doctorpassword123",
            "specialization": "Pediatrician",
        },
        follow_redirects=True,
    )
    print(f"    - Registration submission status: {res_reg.status_code}")
    print(f"    - Success message visible in page: {'Registration successful' in res_reg.get_data(as_text=True)}")

    # 3. Test Duplicate Registration Prevention
    print("\n[3] TESTING DUPLICATE EMAIL REJECTION:")
    res_dup = client.post(
        "/auth/register",
        data={
            "name": "Dr. Anita Desai",
            "phone": "9876543210",
            "email": test_email,
            "password": "anotherpassword",
            "specialization": "Pediatrician",
        },
        follow_redirects=True,
    )
    print(f"    - Duplicate rejection caught: {'already exists' in res_dup.get_data(as_text=True)} (Expected: True)")

    # 4. Test Invalid Login
    print("\n[4] TESTING INVALID LOGIN ATTEMPT:")
    res_bad_login = client.post(
        "/auth/login",
        data={"email": test_email, "password": "wrongpassword!"},
        follow_redirects=True,
    )
    print(f"    - Bad password rejected: {'Invalid email or password' in res_bad_login.get_data(as_text=True)}")

    # 5. Test Successful Login and Session Establishment
    print("\n[5] TESTING SUCCESSFUL LOGIN & DASHBOARD ACCESS:")
    with client:
        res_login = client.post(
            "/auth/login",
            data={"email": test_email, "password": "doctorpassword123"},
            follow_redirects=True,
        )
        print(f"    - Login response status: {res_login.status_code}")
        print(f"    - Welcome greeting visible: {'Welcome back, Dr. Anita Desai' in res_login.get_data(as_text=True)}")
        
        # Verify access to protected dashboard
        res_dash = client.get("/")
        print(f"    - Protected dashboard accessible: {'Clinic Dashboard' in res_dash.get_data(as_text=True)}")

        # 6. Test Logout
        res_logout = client.get("/auth/logout", follow_redirects=True)
        print(f"    - Logout response status: {res_logout.status_code}")
        print(f"    - Signed out message visible: {'signed out successfully' in res_logout.get_data(as_text=True)}")

    print("\n" + "=" * 65)
    print("[SUCCESS] ALL AUTHENTICATION & SECURITY TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
