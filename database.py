"""
database.py - Database setup and connection management for GramDoc.
Uses Python's built-in sqlite3 module. No external database server required.
"""

import os
import sqlite3

# Determine absolute path to gramdoc.db so it always saves in the project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "gramdoc.db")


def get_db_path() -> str:
    """Return the absolute path to the SQLite database file."""
    return os.environ.get("GRAMDOC_DB_PATH", DEFAULT_DB_PATH)


def get_db_connection(db_path: str = None) -> sqlite3.Connection:
    """
    Create and return a configured SQLite connection.
    - Enables foreign key constraint enforcement.
    - Sets row_factory to sqlite3.Row to access columns by name (e.g. row['name']).
    """
    path = db_path or get_db_path()
    conn = sqlite3.connect(path)
    # Enable access to columns by dictionary key
    conn.row_factory = sqlite3.Row
    # Enforce foreign key constraints in SQLite
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: str = None) -> None:
    """
    Initialize all database tables if they do not exist already.
    Creates 7 relational tables:
      1. doctors
      2. patients
      3. visits
      4. medicines
      5. prescriptions
      6. referrals
      7. appointments
    """
    path = db_path or get_db_path()
    conn = get_db_connection(path)
    cursor = conn.cursor()

    # 1. Doctors table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        specialization TEXT DEFAULT 'General Physician',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Patients table (scoped per doctor via doctor_id)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT NOT NULL,
        village TEXT NOT NULL,
        allergies TEXT DEFAULT 'None',
        chronic_conditions TEXT DEFAULT 'None',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
    );
    """)

    # Safe schema migration for existing databases lacking patients.doctor_id
    cursor.execute("PRAGMA table_info(patients);")
    patient_cols = [col["name"] for col in cursor.fetchall()]
    if "doctor_id" not in patient_cols:
        cursor.execute("ALTER TABLE patients ADD COLUMN doctor_id INTEGER;")
        # Assign existing patients to the doctor of their first visit, or fallback to earliest doctor
        cursor.execute("""
            UPDATE patients
            SET doctor_id = COALESCE(
                (SELECT v.doctor_id FROM visits v WHERE v.patient_id = patients.id ORDER BY v.id ASC LIMIT 1),
                (SELECT d.id FROM doctors d ORDER BY d.id ASC LIMIT 1)
            )
            WHERE doctor_id IS NULL;
        """)

    # 3. Visits (Consultation Records) table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS visits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        doctor_id INTEGER NOT NULL,
        visit_date DATE NOT NULL,
        blood_pressure TEXT,
        temperature REAL,
        weight REAL,
        symptoms TEXT NOT NULL,
        diagnosis TEXT NOT NULL,
        doctor_notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE RESTRICT
    );
    """)

    # 4. Medicines (Stock Inventory) table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        category TEXT DEFAULT 'General',
        unit TEXT NOT NULL DEFAULT 'Tablets',
        quantity INTEGER NOT NULL DEFAULT 0,
        min_threshold INTEGER NOT NULL DEFAULT 20,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 5. Prescriptions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prescriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        visit_id INTEGER NOT NULL,
        medicine_name TEXT NOT NULL,
        dosage TEXT NOT NULL,
        duration TEXT NOT NULL,
        instructions TEXT,
        FOREIGN KEY (visit_id) REFERENCES visits(id) ON DELETE CASCADE
    );
    """)

    # 6. Referrals (Hospital Referrals) table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS referrals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        visit_id INTEGER,
        doctor_id INTEGER NOT NULL,
        hospital_name TEXT NOT NULL,
        reason TEXT NOT NULL,
        urgency TEXT DEFAULT 'Routine',
        status TEXT DEFAULT 'Pending',
        referral_date DATE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (visit_id) REFERENCES visits(id) ON DELETE SET NULL,
        FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE RESTRICT
    );
    """)

    # 7. Appointments table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        doctor_id INTEGER NOT NULL,
        appointment_date DATE NOT NULL,
        appointment_time TEXT NOT NULL,
        reason TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Scheduled',
        visit_id INTEGER,
        notes TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE,
        FOREIGN KEY (visit_id) REFERENCES visits(id) ON DELETE SET NULL
    );
    """)

    conn.commit()
    conn.close()


def verify_db(db_path: str = None) -> list[str]:
    """Inspect the database and return a list of existing table names."""
    path = db_path or get_db_path()
    conn = get_db_connection(path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
    tables = [row["name"] for row in cursor.fetchall()]
    conn.close()
    return tables


if __name__ == "__main__":
    print(f"[*] Initializing GramDoc database at: {get_db_path()}")
    init_db()
    created_tables = verify_db()
    print("[SUCCESS] GramDoc database initialized successfully!")
    print(f"[*] Created {len(created_tables)} tables:")
    for t in created_tables:
        print(f"    - {t}")
