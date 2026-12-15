# GramDoc — Viva Q&A Sheet 🎓

> Prepared answers for common OOP viva questions. Each answer references the exact file and concept in GramDoc.

---

## 🔐 ENCAPSULATION

### Q1. What is Encapsulation? Where have you used it?

**Answer:**
Encapsulation means **bundling data (attributes) and the methods that operate on that data inside a class, and restricting direct access to internal state**.

In GramDoc:
- In `models/person.py`, the `_password_hash` attribute uses a **single underscore** to signal it is private — outside code must call `set_password()` and `check_password()` instead of reading the hash directly.
- In `models/medicine.py`, the `quantity` is modified **only** through `adjust_stock(amount)`, which validates that stock never goes below zero.
- In `models/patient.py`, `age` is validated inside `__init__` — if age < 0 a `ValueError` is raised immediately.

```python
# models/medicine.py
def adjust_stock(self, amount):
    new_qty = self._quantity + amount      # private; not touched from outside
    if new_qty < 0:
        raise ValueError("Stock cannot go negative")
    self._quantity = new_qty
```

---

### Q2. What is the difference between private and protected in Python?

**Answer:**
Python uses naming conventions (not keywords):
- `_name` (single underscore) → **protected** — meant for internal or subclass use; accessible but discouraged externally.
- `__name` (double underscore) → **private** — name-mangled to `_ClassName__name`; much harder to access from outside.

In GramDoc we use `_password_hash` (protected) in `Doctor` — subclasses or service code can access it if needed, but it signals "do not touch directly from routes/templates."

---

## 🧬 INHERITANCE

### Q3. What is Inheritance? Show an example from your project.

**Answer:**
Inheritance allows a **child class to reuse code from a parent class** and add/override behaviour.

In GramDoc, the hierarchy is:
```
Person (base)
  ├── Doctor (child)
  └── Patient (child)
```

`Person` (`models/person.py`) defines common attributes: `name`, `email`, and the abstract `get_summary()` interface.
`Doctor` and `Patient` both call `super().__init__(name, email)` to initialise shared fields, then add their own (e.g., `specialization` for Doctor; `blood_group` for Patient).

```python
# models/doctor.py
class Doctor(Person):              # Doctor INHERITS from Person
    def __init__(self, name, email, qualification, specialization):
        super().__init__(name, email)   # reuse Person's __init__
        self.qualification  = qualification
        self.specialization = specialization
```

---

### Q4. What is `super()` and why is it used?

**Answer:**
`super()` returns a proxy to the **parent class**, allowing the child to call the parent's methods without hard-coding the parent's name. This is important when the inheritance chain changes — only the `class ChildName(ParentName):` line needs updating.

---

## 🔄 POLYMORPHISM

### Q5. What is Polymorphism? Where is it in your project?

**Answer:**
Polymorphism means **"many forms"** — the same method name behaves differently depending on which class's object calls it.

In GramDoc, both `Doctor` and `Patient` inherit from `Person` and both implement `get_summary()`, but the output is different:

```python
# models/doctor.py
def get_summary(self):
    return f"Dr. {self.name} | {self.specialization} | {self.qualification}"

# models/patient.py
def get_summary(self):
    return f"Patient: {self.name} | Age: {self.age} | Village: {self.village}"
```

This code demonstrates polymorphism:
```python
people = [Doctor("Dr. A", ...), Patient("Ram", ...)]
for person in people:
    print(person.get_summary())   # same call → different output
```

---

### Q6. What is Method Overriding?

**Answer:**
When a child class provides its own version of a method that already exists in the parent class. The child's version **replaces** (overrides) the parent's version when called on a child object.

In GramDoc: `get_summary()` is defined in `Person` (returns basic info), and overridden in both `Doctor` and `Patient` with specialised output.

---

## 🪟 ABSTRACTION

### Q7. What is Abstraction? Where have you used it?

**Answer:**
Abstraction means **hiding implementation complexity and exposing only a clean interface**. In Python, this is achieved using the `abc` module — `ABC` (Abstract Base Class) and `@abstractmethod`.

In GramDoc, `repositories/base_repository.py` defines:
```python
from abc import ABC, abstractmethod

class BaseRepository(ABC):
    @abstractmethod
    def add(self, entity): ...

    @abstractmethod
    def get_by_id(self, entity_id): ...

    @abstractmethod
    def get_all(self): ...

    @abstractmethod
    def update(self, entity_id, data): ...

    @abstractmethod
    def delete(self, entity_id): ...
```

Every concrete repository (`DoctorRepository`, `PatientRepository`, etc.) **must** implement all five methods. If even one is missing, Python raises a `TypeError` and refuses to create an object.

This enforces a **contract** — service classes always know these five methods exist, regardless of which repository they use.

---

### Q8. Can you create an object of an Abstract class?

**Answer:**
**No.** Attempting `BaseRepository()` raises:
```
TypeError: Can't instantiate abstract class BaseRepository with abstract methods ...
```

This is by design — the abstract class is a **blueprint**, not a usable object.

---

## 🌐 FLASK & WEB CONCEPTS

### Q9. What is a Blueprint in Flask?

**Answer:**
A Blueprint is a way to **organise routes into separate modules**. Instead of putting all 20+ routes in one `app.py`, GramDoc splits them:
- `auth_bp` — login/register/logout
- `patients_bp` — patient CRUD
- `visit_bp` — consultations
- `inventory_bp` — medicine stock
- `main_bp` — dashboard + referrals

Each blueprint is registered in `app.py` with a URL prefix:
```python
app.register_blueprint(patients_bp, url_prefix="/patients")
```

---

### Q10. What is the `login_required` decorator in your project?

**Answer:**
It's a custom function decorator in `routes/auth_routes.py` that **wraps any route function** to check if `doctor_id` exists in the Flask session. If not, the user is redirected to the login page.

```python
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "doctor_id" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated
```
This is also an example of **higher-order functions** (a function that takes another function as argument).

---

### Q11. Why SQLite? Why not MySQL/PostgreSQL?

**Answer:**
GramDoc is designed for **rural areas with unreliable internet and shared computers**. SQLite:
- Requires **no installation**, no server, no configuration
- Stores the entire database in a **single file** (`gramdoc.db`)
- Works completely **offline**
- Is part of Python's standard library (`import sqlite3`)

For a single-clinic deployment, SQLite is perfectly adequate.

---

## 🏥 DOMAIN QUESTIONS

### Q12. Explain the data flow when a doctor records a new consultation.

**Answer:**
1. Doctor navigates to **New Visit** form (`/visits/new/<patient_id>`)
2. Form submits to `visit_routes.py` → `new_visit()`
3. Route calls `ClinicService.record_visit()` (Service Layer)
4. `record_visit()` calls `VisitRepository.add()` (Repository Layer)
5. Repository executes `INSERT INTO visits …` (Database Layer)
6. For each prescription row, `INSERT INTO prescriptions …` is called
7. Flask redirects to the patient detail page

This demonstrates **Separation of Concerns** — each layer has one job.

---

### Q13. How does the allergy alert work?

**Answer:**
In `models/patient.py`, the `has_allergy_alert()` method returns `True` if the `allergies` field is non-empty. In `templates/patients/detail.html`, a red warning banner is shown using Jinja2's `{% if patient.has_allergy_alert() %}`. This is a practical example of Encapsulation — the alert logic lives in the model, not in the template.

---

### Q14. What security measures are implemented?

**Answer:**
1. **Password hashing** — Werkzeug's `generate_password_hash()` uses scrypt; plain-text passwords are never stored.
2. **Session-based auth** — `doctor_id` is stored in a server-side signed session cookie.
3. **`login_required` decorator** — All protected routes are guarded.
4. **No raw SQL from user input** — All database queries use parameterised statements (`?` placeholders) to prevent SQL injection.

---

*Good luck with your viva! 🙏*
