"""
routes/patient_routes.py - Blueprint for Patient Management.
Handles listing, multi-field search (name, village, phone), creation, viewing, and updating.
"""

import csv
import io
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    Response,
    session,
)
from routes.auth_routes import login_required
from services.patient_service import PatientService
from services.clinic_service import ClinicService

patients_bp = Blueprint("patients", __name__, url_prefix="/patients")
patient_service = PatientService()
clinic_service = ClinicService()


@patients_bp.route("/export.csv")
@login_required
def export_csv():
    """
    Exports all registered patient records as a downloadable CSV spreadsheet.
    Uses Python's standard library csv module (zero extra dependencies).
    """
    doctor_id = session.get("doctor_id")
    patients = patient_service.search_patients("", doctor_id=doctor_id)
    output = io.StringIO()
    writer = csv.writer(output)
    # Header row
    writer.writerow([
        "Patient ID",
        "Name",
        "Phone",
        "Age",
        "Gender",
        "Village",
        "Allergies",
        "Chronic Conditions",
        "Registration Date",
    ])
    for p in patients:
        writer.writerow([
            p.id,
            p.name,
            p.phone,
            p.age,
            p.gender,
            p.village,
            p.allergies,
            p.chronic_conditions,
            p.created_at,
        ])
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=gramdoc_patients.csv"},
    )


@patients_bp.route("/")
@login_required
def index():
    """
    List and search patients.
    Supports query parameter 'q' to search by name, village, or phone.
    """
    doctor_id = session.get("doctor_id")
    search_query = request.args.get("q", "").strip()
    patients = patient_service.search_patients(search_query, doctor_id=doctor_id)
    total_count = patient_service.get_total_count(doctor_id=doctor_id)

    return render_template(
        "patients/index.html",
        patients=patients,
        search_query=search_query,
        total_count=total_count,
    )


@patients_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_patient():
    """Register a new patient into the clinic system."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        age = request.form.get("age", "").strip()
        gender = request.form.get("gender", "Male").strip()
        village = request.form.get("village", "").strip()
        allergies = request.form.get("allergies", "None").strip()
        chronic_conditions = request.form.get("chronic_conditions", "None").strip()

        try:
            patient = patient_service.create_patient(
                name=name,
                phone=phone,
                age=int(age) if age else 0,
                gender=gender,
                village=village,
                allergies=allergies,
                chronic_conditions=chronic_conditions,
                doctor_id=session.get("doctor_id"),
            )
            flash(f"Patient '{patient.name}' registered successfully!", "success")
            return redirect(url_for("patients.detail", patient_id=patient.id))
        except ValueError as err:
            flash(str(err), "danger")
            return render_template(
                "patients/form.html",
                is_edit=False,
                patient={
                    "name": name,
                    "phone": phone,
                    "age": age,
                    "gender": gender,
                    "village": village,
                    "allergies": allergies,
                    "chronic_conditions": chronic_conditions,
                },
            )

    return render_template("patients/form.html", is_edit=False, patient=None)


@patients_bp.route("/<int:patient_id>")
@login_required
def detail(patient_id: int):
    """
    Patient Medical Chart:
    Displays demographic info, prominent allergy warnings, and complete consultation history.
    """
    patient = patient_service.get_patient(patient_id)
    if not patient:
        flash(f"Patient with ID #{patient_id} does not exist.", "warning")
        return redirect(url_for("patients.index"))

    # Fetch chronological visit history for this patient
    visits = clinic_service.get_patient_history(patient_id)

    return render_template(
        "patients/detail.html",
        patient=patient,
        visits=visits,
    )


@patients_bp.route("/<int:patient_id>/edit", methods=["GET", "POST"])
@login_required
def edit_patient(patient_id: int):
    """Edit patient demographics and medical background."""
    patient = patient_service.get_patient(patient_id)
    if not patient:
        flash(f"Patient with ID #{patient_id} does not exist.", "warning")
        return redirect(url_for("patients.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        age = request.form.get("age", "").strip()
        gender = request.form.get("gender", "Male").strip()
        village = request.form.get("village", "").strip()
        allergies = request.form.get("allergies", "None").strip()
        chronic_conditions = request.form.get("chronic_conditions", "None").strip()

        try:
            patient_service.update_patient(
                patient_id=patient_id,
                name=name,
                phone=phone,
                age=int(age) if age else 0,
                gender=gender,
                village=village,
                allergies=allergies,
                chronic_conditions=chronic_conditions,
            )
            flash(f"Patient '{name}' details updated successfully!", "success")
            return redirect(url_for("patients.detail", patient_id=patient_id))
        except ValueError as err:
            flash(str(err), "danger")
            return render_template(
                "patients/form.html",
                is_edit=True,
                patient=patient.display_info(),
            )

    return render_template(
        "patients/form.html",
        is_edit=True,
        patient=patient.display_info(),
    )
