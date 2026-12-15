"""
seed_data.py  —  GramDoc Realistic Sample Data
================================================
Run this ONCE to populate the database with demo data.
Usage:  python seed_data.py

OOP PILLAR: ENCAPSULATION — model class objects are created so that private
validation rules (age checks, stock checks, urgency checks) are always enforced
before any INSERT reaches the database.
"""

import sys
import os
import sqlite3

# Add project root to path so models / database are importable
sys.path.insert(0, os.path.dirname(__file__))

from database import init_db, get_db_connection, get_db_path

# ── Helpers ─────────────────────────────────────────────────────────────────────

def get_conn():
    return get_db_connection()

# ── 1. Clear tables ──────────────────────────────────────────────────────────────

def clear_tables(conn):
    cur = conn.cursor()
    # Disable FK for delete order
    cur.execute("PRAGMA foreign_keys = OFF")
    for t in ("prescriptions", "referrals", "visits", "patients",
              "medicines", "doctors"):
        cur.execute(f"DELETE FROM {t}")
    cur.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    print("  [clear] All tables cleared.")

# ── 2. Doctors ───────────────────────────────────────────────────────────────────

def seed_doctors(conn):
    """
    OOP PILLAR: ENCAPSULATION
    Doctor objects keep the password hash private; outsiders call set_password().
    """
    from models.doctor import Doctor

    doctors_data = [
        ("Dr. Anita Sharma",  "9911223344", "anita@gramdoc.in",  "Cardiology"),
        ("Dr. Ravi Patel",    "9922334455", "ravi@gramdoc.in",   "General Medicine"),
        ("Dr. Sunita Verma",  "9933445566", "sunita@gramdoc.in", "Ayurveda"),
    ]
    passwords = ["clinic123", "clinic456", "clinic789"]

    ids = []
    cur = conn.cursor()
    for (name, phone, email, spec), pwd in zip(doctors_data, passwords):
        doc = Doctor(None, name, phone, email, "", spec)  # OOP: Doctor inherits Person
        doc.set_password(pwd)                              # Encapsulation: hashes internally
        cur.execute(
            "INSERT INTO doctors (name,phone,email,password_hash,specialization) VALUES (?,?,?,?,?)",
            (doc.name, phone, doc.email, doc._password_hash, doc.specialization)
        )
        ids.append(cur.lastrowid)
        print(f"  [doctor] {doc.name}")
    conn.commit()
    return ids

# ── 3. Patients ──────────────────────────────────────────────────────────────────

def seed_patients(conn):
    """
    OOP PILLAR: INHERITANCE + POLYMORPHISM
    Patient inherits Person; get_summary() is overridden to show village + age.
    """
    from models.patient import Patient

    patients_data = [
        # name, phone, age, gender, village, allergies, chronic_conditions
        ("Ramesh Kumar",  "9876543210", 45, "Male",   "Chandpur",     "Penicillin",         "Hypertension"),
        ("Savitri Devi",  "9812345678", 32, "Female", "Nangloi",      "None",               "None"),
        ("Arjun Singh",   "9823456789", 8,  "Male",   "Rajpur Khurd", "Sulfa drugs",        "None"),
        ("Meena Bai",     "9834567890", 60, "Female", "Kheda",        "Aspirin",            "Diabetes"),
        ("Suresh Yadav",  "9845678901", 27, "Male",   "Barauli",      "None",               "None"),
        ("Priya Kumari",  "9856789012", 19, "Female", "Fatehpur",     "Ibuprofen, Latex",   "None"),
    ]

    ids = []
    cur = conn.cursor()
    for name, phone, age, gender, village, allergies, chronic in patients_data:
        p = Patient(None, name, phone, age, gender, village, allergies, chronic)   # OOP: age validated
        cur.execute(
            "INSERT INTO patients (name,phone,age,gender,village,allergies,chronic_conditions) VALUES (?,?,?,?,?,?,?)",
            (p.name, phone, p.age, p.gender, p.village, allergies, chronic)
        )
        ids.append(cur.lastrowid)
        flag = " [!] ALLERGY" if allergies not in ("None", "") else ""
        print(f"  [patient] {p.name}, {p.age}y, {p.village}{flag}")
    conn.commit()
    return ids

# ── 4. Medicines ─────────────────────────────────────────────────────────────────

def seed_medicines(conn):
    """
    OOP PILLAR: ENCAPSULATION
    Medicine.is_low_stock() encapsulates threshold comparison.
    """
    from models.medicine import Medicine

    medicines_data = [
        # name, category, unit, quantity, min_threshold
        ("Paracetamol 500mg",  "Analgesic",    "Tablet",  200, 30),
        ("Amoxicillin 250mg",  "Antibiotic",   "Capsule", 150, 20),
        ("ORS Sachet",         "Rehydration",  "Sachet",  80,  20),
        ("Metformin 500mg",    "Antidiabetic", "Tablet",  12,  25),   # LOW STOCK
        ("Cetirizine 10mg",    "Antihistamine","Tablet",  5,   15),   # LOW STOCK
        ("Antacid Syrup",      "GI",           "Bottle",  40,  10),
        ("Iron + Folic Acid",  "Supplement",   "Tablet",  100, 30),
        ("Ibuprofen 400mg",    "NSAID",        "Tablet",  90,  20),
    ]

    ids = []
    cur = conn.cursor()
    for name, cat, unit, qty, threshold in medicines_data:
        m = Medicine(None, name, cat, unit, qty, threshold)   # OOP: low_stock logic inside
        cur.execute(
            "INSERT INTO medicines (name,category,unit,quantity,min_threshold) VALUES (?,?,?,?,?)",
            (m.name, m.category, m.unit, m.quantity, m.min_threshold)
        )
        ids.append(cur.lastrowid)
        flag = " [LOW STOCK]" if m.is_low_stock() else ""
        print(f"  [medicine] {m.name} qty={m.quantity}{flag}")
    conn.commit()
    return ids

# ── 5. Visits ────────────────────────────────────────────────────────────────────

def seed_visits(conn, doctor_ids, patient_ids):
    """Records clinical consultations (no ORM — direct INSERT matches actual schema)."""
    from datetime import date

    visits_data = [
        # patient_idx, doctor_idx, date, BP, temp, weight, symptoms, diagnosis, notes
        (0, 1, "2024-11-10", "140/90", 98.6, 72, "Chest pain, breathlessness",
         "Hypertensive crisis", "Advised rest, low-salt diet. Follow-up in 1 week."),
        (1, 1, "2024-11-12", "110/70", 102.4, 58, "Fever, body ache since 3 days",
         "Viral fever", "Paracetamol SOS, plenty of fluids."),
        (2, 0, "2024-11-13", "-", 101.2, 26, "Ear pain, difficulty swallowing",
         "Acute Tonsillitis", "Amoxicillin course, warm saline gargles."),
        (3, 0, "2024-11-14", "130/80", 98.2, 68, "Increased thirst, frequent urination",
         "Type 2 Diabetes — newly detected", "Metformin started. Diet counselling given."),
        (4, 1, "2024-11-15", "100/68", 99.1, 65, "Loose motions, vomiting x2",
         "Acute gastroenteritis", "ORS, bland diet. Refer if no improvement."),
        (5, 2, "2024-11-15", "118/76", 98.4, 54, "Skin rash, itching both arms",
         "Allergic dermatitis", "Avoid latex. Cetirizine prescribed."),
    ]

    visit_ids = []
    cur = conn.cursor()
    for p_idx, d_idx, vdate, bp, temp, wt, symptoms, diagnosis, notes in visits_data:
        cur.execute(
            """INSERT INTO visits
               (patient_id, doctor_id, visit_date, blood_pressure, temperature,
                weight, symptoms, diagnosis, doctor_notes)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (patient_ids[p_idx], doctor_ids[d_idx], vdate, bp, temp, wt,
             symptoms, diagnosis, notes)
        )
        vid = cur.lastrowid
        visit_ids.append(vid)
        print(f"  [visit] id={vid} — {diagnosis[:45]}")
    conn.commit()

    # Prescriptions (text-based, matches actual schema)
    prescriptions = [
        # (visit_idx, medicine_name, dosage, duration, instructions)
        (0, "Paracetamol 500mg",  "1 tab twice daily",   "7 days",  "After meals"),
        (1, "Paracetamol 500mg",  "1 tab if fever>100F", "5 days",  "With water"),
        (1, "Ibuprofen 400mg",    "1 tab twice daily",   "3 days",  "After food"),
        (2, "Amoxicillin 250mg",  "1 cap three times",   "7 days",  "Complete full course"),
        (3, "Metformin 500mg",    "1 tab twice daily",   "30 days", "Before meals, monitor sugar"),
        (4, "ORS Sachet",         "1 sachet in 200ml",   "3 days",  "Drink slowly"),
        (5, "Cetirizine 10mg",    "1 tab at night",      "5 days",  "Avoid driving"),
    ]
    for v_idx, med_name, dosage, duration, instructions in prescriptions:
        cur.execute(
            """INSERT INTO prescriptions (visit_id, medicine_name, dosage, duration, instructions)
               VALUES (?,?,?,?,?)""",
            (visit_ids[v_idx], med_name, dosage, duration, instructions)
        )
    conn.commit()
    print(f"  [prescriptions] {len(prescriptions)} rows inserted")
    return visit_ids

# ── 6. Referrals ─────────────────────────────────────────────────────────────────

def seed_referrals(conn, doctor_ids, patient_ids, visit_ids):
    """
    OOP PILLAR: ENCAPSULATION
    Referral validates urgency in __init__ before any DB write.
    """
    from models.referral import Referral
    from datetime import date

    referrals_data = [
        # patient_idx, doctor_idx, visit_idx, hospital, reason, urgency, status
        (0, 0, 0, "Safdarjung Hospital, Delhi",
         "Cardiac evaluation — Echo and stress test needed", "urgent", "Pending"),
        (2, 0, 2, "District Hospital ENT Dept",
         "Tonsillectomy evaluation", "routine", "Pending"),
        (3, 1, 3, "AIIMS Diabetology OPD",
         "Endocrinologist review for newly detected T2DM", "routine", "Completed"),
        (4, 1, 4, "District Hospital",
         "IV fluids — severe dehydration", "emergency", "Pending"),
    ]

    cur = conn.cursor()
    today = date.today().isoformat()
    for p_idx, d_idx, v_idx, hospital, reason, urgency, status in referrals_data:
        r = Referral(None, patient_ids[p_idx], doctor_ids[d_idx],   # OOP: urgency validated
                     hospital, reason, visit_ids[v_idx], urgency, status)
        cur.execute(
            """INSERT INTO referrals
               (patient_id, visit_id, doctor_id, hospital_name, reason,
                urgency, status, referral_date)
               VALUES (?,?,?,?,?,?,?,?)""",
            (r.patient_id, visit_ids[v_idx], r.doctor_id,
             r.hospital_name, r.reason, r.urgency, status, today)
        )
        print(f"  [referral] {hospital[:40]} — {urgency.upper()} [{status}]")
    conn.commit()

# ── MAIN ─────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n" + "=" * 62)
    print("  GramDoc — Seed Data Script")
    print("=" * 62)

    # Ensure tables exist
    init_db()
    conn = get_conn()

    print("\n[1] Clearing existing data …")
    clear_tables(conn)

    print("\n[2] Seeding doctors …")
    doctor_ids = seed_doctors(conn)

    print("\n[3] Seeding patients …")
    patient_ids = seed_patients(conn)

    print("\n[4] Seeding medicines …")
    medicine_ids = seed_medicines(conn)

    print("\n[5] Seeding visits + prescriptions …")
    visit_ids = seed_visits(conn, doctor_ids, patient_ids)

    print("\n[6] Seeding referrals …")
    seed_referrals(conn, doctor_ids, patient_ids, visit_ids)

    conn.close()

    print("\n" + "=" * 62)
    print("  ✅  Seed complete!")
    print("  → Run the app : python app.py")
    print("  → Login email : anita@gramdoc.in")
    print("  → Password    : clinic123")
    print("=" * 62 + "\n")
