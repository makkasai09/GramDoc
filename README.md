# GramDoc 🏥 — Rural Doctor Assistant

> A Python Flask web application that demonstrates all **4 OOP Pillars** through a real-world clinic management system built for rural healthcare workers.

---

## 🗂 Project Structure

```
gramdoc/
├── app.py                    # Flask application factory
├── database.py               # SQLite setup + init_db()
├── seed_data.py              # Populate DB with realistic demo data
│
├── models/                   # OOP Core (Part 2)
│   ├── person.py             # Base class — Encapsulation + Abstraction
│   ├── doctor.py             # Inheritance + Polymorphism (get_summary)
│   ├── patient.py            # Inheritance + Polymorphism (get_summary)
│   ├── medicine.py           # Encapsulation (inventory logic)
│   ├── visit.py              # Clinical consultation model
│   ├── prescription.py       # Prescription line item
│   └── referral.py           # Hospital referral model
│
├── repositories/             # Abstraction via ABC (Part 3)
│   ├── base_repository.py    # Abstract Base Class with @abstractmethod
│   ├── doctor_repository.py
│   ├── patient_repository.py
│   ├── medicine_repository.py
│   ├── visit_repository.py
│   └── referral_repository.py
│
├── services/                 # Business Logic Layer (Part 3)
│   ├── auth_service.py
│   ├── patient_service.py
│   ├── inventory_service.py
│   └── clinic_service.py
│
├── routes/                   # Flask Blueprints (Parts 4–7)
│   ├── auth_routes.py        # Login / Register / Logout
│   ├── main_routes.py        # Dashboard + Referrals
│   ├── patient_routes.py     # Patient CRUD + CSV export
│   ├── visit_routes.py       # Consultation + Print Prescription
│   └── inventory_routes.py   # Medicine inventory management
│
├── templates/                # Jinja2 HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── auth/
│   ├── patients/
│   ├── visits/
│   ├── inventory/
│   └── referrals/
│
├── static/
│   └── style.css             # Offline-first CSS, mobile-friendly
│
├── test_models.py            # Part 2 tests
├── test_services.py          # Part 3 tests
├── test_auth.py              # Part 4 tests
├── test_patients_visits.py   # Part 5 tests
├── test_inventory.py         # Part 6 tests
├── test_dashboard_referrals.py # Part 7 tests
├── test_mobile_and_export.py # Part 8 tests
└── test_all.py               # Master test runner (Part 9)
```

---

## 🚀 Setup & Run

### 1. Prerequisites
- Python 3.10+
- pip

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialise the database
```bash
python database.py
```

### 4. Load sample data (for demo)
```bash
python seed_data.py
```

### 5. Run the application
```bash
python app.py
```

Visit: **http://localhost:5000**

### 6. Login credentials (after seed_data.py)
| Email | Password |
|-------|----------|
| anita@gramdoc.in | clinic123 |
| ravi@gramdoc.in  | clinic456 |
| sunita@gramdoc.in| clinic789 |

---

## ✅ Run Tests

```bash
# Run all tests at once
python test_all.py

# Run individual test suites
python test_models.py
python test_services.py
python test_auth.py
python test_patients_visits.py
python test_inventory.py
python test_dashboard_referrals.py
python test_mobile_and_export.py
```

---

## 🏛 OOP Pillars — Where to Find Them

| Pillar | Where in Code | Example |
|--------|---------------|---------|
| **Encapsulation** | `models/person.py`, `models/medicine.py` | `_password_hash` private attribute; `is_low_stock()` hides threshold logic |
| **Inheritance** | `models/doctor.py`, `models/patient.py` | Both inherit `Person`; share `name`, `email`, `get_info()` |
| **Polymorphism** | `models/doctor.py`, `models/patient.py` | Both override `get_summary()` differently; same method call, different output |
| **Abstraction** | `repositories/base_repository.py` | `ABC` + `@abstractmethod` forces every repository to implement `add`, `get_by_id`, `get_all`, `update`, `delete` |

---

## 🌐 Features

| Feature | Route |
|---------|-------|
| Doctor Login / Register | `/auth/login` |
| Patient Dashboard | `/patients/` |
| Add / Edit Patient | `/patients/add` |
| Patient Detail + Visit Timeline | `/patients/<id>` |
| New Consultation + Prescription | `/visits/new/<patient_id>` |
| Print Prescription Slip | `/visits/print/<visit_id>` |
| Medicine Inventory | `/inventory/` |
| Adjust Stock | `/inventory/adjust/<id>` |
| Doctor Dashboard (KPIs) | `/` |
| Hospital Referrals | `/referrals/` |
| Export Patients CSV | `/patients/export` |

---

## 📋 Tech Stack

| Component | Technology |
|-----------|-----------|
| Web Framework | Flask 3.x |
| Database | SQLite (built-in, no server needed) |
| Templating | Jinja2 |
| Password Hashing | Werkzeug (scrypt) |
| Styling | Pure CSS (no CDN, no npm) |
| Python | 3.10+ |

> **Fully offline.** No internet connection required.

---

## 👩‍💻 Author

Built as a college project to demonstrate Python OOP concepts through a real-world rural healthcare use case.
