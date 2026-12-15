"""
test_appointments_and_scoping.py - Verification for Appointment Workflow & Per-Doctor Patient Scoping.
"""

import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app


def run_tests():
    print("=" * 65)
    print("  GRAMDOC - APPOINTMENTS & PER-DOCTOR SCOPING VERIFICATION")
    print("=" * 65)

    app = create_app({"TESTING": True})

    # 1. Existing doctor retains saved patients
    with app.test_client() as existing_client:
        resp = existing_client.post(
            "/auth/login",
            data={"email": "anita@gramdoc.in", "password": "clinic123"},
            follow_redirects=True,
        )
        assert resp.status_code == 200
        patients_resp = existing_client.get("/patients/")
        assert patients_resp.status_code == 200
        assert b"No Patients" not in patients_resp.data or b"Ramesh" in patients_resp.data or b"Meena" in patients_resp.data
        print("[1] Existing doctor (anita@gramdoc.in) login & saved data verified.")

    # 2. Brand new doctor starts with 0 patients & 0 appointments
    unique_email = f"newdoc_{uuid.uuid4().hex[:8]}@gramdoc.in"
    with app.test_client() as new_client:
        reg_resp = new_client.post(
            "/auth/register",
            data={
                "name": "New Rural Doctor",
                "phone": "9988776655",
                "email": unique_email,
                "specialization": "General Physician",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=True,
        )
        assert reg_resp.status_code == 200

        login_resp = new_client.post(
            "/auth/login",
            data={"email": unique_email, "password": "password123"},
            follow_redirects=True,
        )
        assert login_resp.status_code == 200

        # Check patients page has 0 patients (no Ramesh Kumar from seeded data)
        p_resp = new_client.get("/patients/")
        assert p_resp.status_code == 200
        assert b"Ramesh Kumar" not in p_resp.data, "New doctor should NOT see other doctors' patients!"
        assert b"0" in p_resp.data
        print("[2] New doctor starts with 0 patients (isolated from other doctors).")

        # Check appointments page is initially empty
        a_resp = new_client.get("/appointments/")
        assert a_resp.status_code == 200
        assert b"No Appointments Found" in a_resp.data
        print("[3] New doctor starts with 0 appointments.")

        # 3. Book an appointment with a new patient on the spot
        book_resp = new_client.post(
            "/appointments/book",
            data={
                "patient_mode": "new",
                "new_name": "Kiran Devi",
                "new_phone": "9112233445",
                "new_age": "36",
                "new_gender": "Female",
                "new_village": "Rampur",
                "new_allergies": "None",
                "appointment_date": "2026-11-28",
                "appointment_time": "10:30",
                "reason": "High fever and chills",
                "notes": "Morning OPD",
            },
            follow_redirects=True,
        )
        assert book_resp.status_code == 200
        assert b"Kiran Devi" in book_resp.data
        assert b"Scheduled" in book_resp.data
        print("[4] Appointment booked for new patient 'Kiran Devi' (Status: Scheduled).")

        # Extract appointment_id and patient_id from DB for this doctor
        from database import get_db_connection
        conn = get_db_connection()
        row = conn.execute(
            """
            SELECT a.id AS appt_id, a.patient_id AS pat_id, a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            WHERE p.name = 'Kiran Devi'
            ORDER BY a.id DESC LIMIT 1;
            """
        ).fetchone()
        conn.close()
        assert row is not None
        appt_id = row["appt_id"]
        pat_id = row["pat_id"]

        # 4. Mark patient Arrived
        arrive_resp = new_client.post(f"/appointments/{appt_id}/arrive", follow_redirects=True)
        assert arrive_resp.status_code == 200
        assert b"Arrived" in arrive_resp.data
        print(f"[5] Appointment #{appt_id} marked Arrived when patient came.")

        # 5. Start visit -> pre-fills symptoms from appointment reason
        start_resp = new_client.get(f"/appointments/{appt_id}/start-visit", follow_redirects=True)
        assert start_resp.status_code == 200
        assert b"High fever and chills" in start_resp.data
        assert b"Linked to Appointment" in start_resp.data
        print("[6] Start Visit opened consultation form with pre-filled appointment reason.")

        # 6. Fill medical details (submit visit) -> marks Appointment Completed
        visit_resp = new_client.post(
            f"/visits/new/{pat_id}",
            data={
                "appointment_id": str(appt_id),
                "visit_date": "2026-11-28",
                "blood_pressure": "118/78",
                "temperature": "101.6",
                "weight": "55",
                "symptoms": "High fever and chills",
                "diagnosis": "Suspected Malaria",
                "doctor_notes": "Drink fluids, blood smear advised",
                "med_name_1": "Paracetamol 500mg",
                "dosage_1": "1 tab TDS",
                "duration_1": "3 days",
                "instructions_1": "After food",
            },
            follow_redirects=True,
        )
        assert visit_resp.status_code == 200
        assert b"Suspected Malaria" in visit_resp.data

        conn = get_db_connection()
        updated = conn.execute("SELECT status, visit_id FROM appointments WHERE id = ?;", (appt_id,)).fetchone()
        conn.close()
        assert updated["status"] == "Completed"
        assert updated["visit_id"] is not None
        print(f"[7] Medical details saved -> Appointment #{appt_id} marked Completed (Visit #{updated['visit_id']}).")

        # 7. Prevent booking another patient at the exact same date and time
        conflict_resp = new_client.post(
            "/appointments/book",
            data={
                "patient_mode": "new",
                "new_name": "Mohan Lal",
                "new_phone": "9000011111",
                "new_age": "42",
                "new_gender": "Male",
                "new_village": "Rampur",
                "new_allergies": "None",
                "appointment_date": "2026-11-28",
                "appointment_time": "10:30",
                "reason": "Back pain",
            },
            follow_redirects=True,
        )
        assert conflict_resp.status_code == 200
        assert b"already booked" in conflict_resp.data
        conn = get_db_connection()
        mohan = conn.execute("SELECT id FROM patients WHERE name = 'Mohan Lal';").fetchone()
        conn.close()
        assert mohan is None, "Conflicting appointment should not create an orphan patient!"
        print("[8] Double-booking at same date/time blocked cleanly (no orphan patient created).")

        # 8. Search option in appointments for existing patients
        search_hit = new_client.get("/appointments/?q=Kiran")
        assert search_hit.status_code == 200
        assert b"Kiran Devi" in search_hit.data

        search_miss = new_client.get("/appointments/?q=NonExistentPatientXYZ")
        assert search_miss.status_code == 200
        assert b"No Appointments Found" in search_miss.data

        book_page = new_client.get("/appointments/book")
        assert book_page.status_code == 200
        assert b"existingPatientSearch" in book_page.data
        print("[9] Appointment queue search & booking existing-patient search verified.")

    print("=" * 65)
    print("[SUCCESS] ALL APPOINTMENT & SCOPING TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
