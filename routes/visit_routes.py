"""
routes/visit_routes.py - Blueprint for Clinical Consultation Visits & Prescriptions.
Handles recording visits, vitals signs, diagnoses, medications, and hospital referrals.
"""

from datetime import date
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
)
from routes.auth_routes import login_required
from services.patient_service import PatientService
from services.clinic_service import ClinicService
from services.inventory_service import InventoryService
from services.appointment_service import AppointmentService

visit_bp = Blueprint("visits", __name__, url_prefix="/visits")
patient_service = PatientService()
clinic_service = ClinicService()
inventory_service = InventoryService()
appointment_service = AppointmentService()


@visit_bp.route("/new/<int:patient_id>", methods=["GET", "POST"])
@login_required
def new_visit(patient_id: int):
    """
    Record a new clinical consultation:
    Captures vital signs, clinical symptoms, diagnosis, prescribed medicines, and optional hospital referral.
    If started from an appointment (appointment_id), marks the appointment Completed upon save.
    """
    patient = patient_service.get_patient(patient_id)
    if not patient:
        flash(f"Patient #{patient_id} does not exist.", "warning")
        return redirect(url_for("patients.index"))

    # Fetch available medicines to provide suggestions in the dropdown/datalist
    medicines = inventory_service.get_all_medicines()

    appointment_id = request.values.get("appointment_id", type=int)
    appointment = appointment_service.get_appointment(appointment_id) if appointment_id else None
    prefill_symptoms = appointment.reason if appointment else ""

    if request.method == "POST":
        visit_date = request.form.get("visit_date", "").strip() or date.today().isoformat()
        blood_pressure = request.form.get("blood_pressure", "").strip()
        temperature_raw = request.form.get("temperature", "").strip()
        weight_raw = request.form.get("weight", "").strip()
        symptoms = request.form.get("symptoms", "").strip()
        diagnosis = request.form.get("diagnosis", "").strip()
        doctor_notes = request.form.get("doctor_notes", "").strip()

        # Parse vital sign floats
        temperature = float(temperature_raw) if temperature_raw else None
        weight = float(weight_raw) if weight_raw else None

        # Parse prescription lines (supports up to 4 items in the form)
        prescriptions = []
        for i in range(1, 5):
            med_name = request.form.get(f"med_name_{i}", "").strip()
            if med_name:
                prescriptions.append({
                    "medicine_name": med_name,
                    "dosage": request.form.get(f"dosage_{i}", "").strip(),
                    "duration": request.form.get(f"duration_{i}", "").strip(),
                    "instructions": request.form.get(f"instructions_{i}", "").strip(),
                })

        # Parse optional hospital referral
        referral_data = None
        hospital_name = request.form.get("hospital_name", "").strip()
        referral_reason = request.form.get("referral_reason", "").strip()
        referral_urgency = request.form.get("referral_urgency", "Routine").strip()

        if hospital_name and referral_reason:
            referral_data = {
                "hospital_name": hospital_name,
                "reason": referral_reason,
                "urgency": referral_urgency,
            }

        try:
            doctor_id = session.get("doctor_id")
            visit = clinic_service.record_visit(
                patient_id=patient_id,
                doctor_id=doctor_id,
                visit_date=visit_date,
                blood_pressure=blood_pressure,
                temperature=temperature,
                weight=weight,
                symptoms=symptoms,
                diagnosis=diagnosis,
                doctor_notes=doctor_notes,
                prescriptions=prescriptions,
                referral_data=referral_data,
            )
            if appointment and appointment.doctor_id == doctor_id:
                appointment_service.mark_completed(appointment.id, visit_id=visit.id)
                flash("Clinical consultation saved & appointment marked Completed!", "success")
            else:
                flash("Clinical consultation record saved successfully!", "success")
            return redirect(url_for("patients.detail", patient_id=patient_id))
        except ValueError as err:
            flash(str(err), "danger")
            return render_template(
                "visits/form.html",
                patient=patient,
                medicines=medicines,
                today_date=visit_date,
                appointment=appointment,
                prefill_symptoms=symptoms or prefill_symptoms,
            )

    return render_template(
        "visits/form.html",
        patient=patient,
        medicines=medicines,
        today_date=date.today().isoformat(),
        appointment=appointment,
        prefill_symptoms=prefill_symptoms,
    )


@visit_bp.route("/<int:visit_id>/print")
@login_required
def print_rx(visit_id: int):
    """
    Printable prescription sheet:
    Formatted cleanly for one-click printing without navigation menus or extra clutter.
    """
    visit = clinic_service.get_visit_details(visit_id)
    if not visit:
        flash(f"Visit #{visit_id} not found.", "warning")
        return redirect(url_for("patients.index"))

    patient = patient_service.get_patient(visit.patient_id)
    return render_template(
        "visits/print_rx.html",
        visit=visit,
        patient=patient,
        doctor_name=session.get("doctor_name", "Doctor"),
        doctor_spec=session.get("doctor_spec", "General Physician"),
    )
