"""
routes/appointment_routes.py - Blueprint for Patient Appointments & OPD Queue.
Workflow:
  1. Book an appointment (for an existing patient or a new walk-in/scheduled patient).
  2. Mark patient as Arrived when they reach the clinic.
  3. Start Consultation / Fill Medical Details -> transitions to visit form and marks Completed.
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
from services.appointment_service import AppointmentService
from services.patient_service import PatientService

appointments_bp = Blueprint("appointments", __name__, url_prefix="/appointments")
appointment_service = AppointmentService()
patient_service = PatientService()


@appointments_bp.route("/")
@login_required
def index():
    """List appointments for the signed-in doctor with optional status filter and patient search."""
    doctor_id = session.get("doctor_id")
    status_filter = request.args.get("status", "").strip()
    search_query = request.args.get("q", "").strip()
    appointments = appointment_service.get_doctor_appointments(
        doctor_id=doctor_id,
        status_filter=status_filter or None,
        query=search_query or None,
    )
    active_today = appointment_service.count_active_today(doctor_id=doctor_id)
    return render_template(
        "appointments/index.html",
        appointments=appointments,
        status_filter=status_filter,
        search_query=search_query,
        active_today=active_today,
    )


@appointments_bp.route("/book", methods=["GET", "POST"])
@login_required
def book():
    """
    Book a new appointment:
    Supports selecting an existing patient OR registering a new patient on the spot.
    """
    doctor_id = session.get("doctor_id")
    patients = patient_service.search_patients("", doctor_id=doctor_id)
    preselected_patient_id = request.args.get("patient_id", type=int)

    if request.method == "POST":
        patient_mode = request.form.get("patient_mode", "existing")
        appointment_date = request.form.get("appointment_date", "").strip() or date.today().isoformat()
        appointment_time = request.form.get("appointment_time", "").strip() or "10:00"
        reason = request.form.get("reason", "").strip()
        notes = request.form.get("notes", "").strip()

        try:
            # Check slot availability before creating a new patient to avoid orphan records
            conflict = appointment_service._repo.has_conflict(doctor_id, appointment_date, appointment_time)
            if conflict:
                raise ValueError(
                    f"Slot {appointment_time} on {appointment_date} is already booked for {conflict['patient_name']}. "
                    "Cannot book another patient at the same date and time."
                )

            if patient_mode == "new":
                name = request.form.get("new_name", "").strip()
                phone = request.form.get("new_phone", "").strip()
                age_raw = request.form.get("new_age", "").strip()
                gender = request.form.get("new_gender", "Male").strip()
                village = request.form.get("new_village", "").strip()
                allergies = request.form.get("new_allergies", "None").strip() or "None"
                chronic = request.form.get("new_chronic", "None").strip() or "None"

                patient = patient_service.create_patient(
                    name=name,
                    phone=phone,
                    age=int(age_raw) if age_raw else 0,
                    gender=gender,
                    village=village,
                    allergies=allergies,
                    chronic_conditions=chronic,
                    doctor_id=doctor_id,
                )
                patient_id = patient.id
            else:
                patient_id_raw = request.form.get("patient_id", "").strip()
                if not patient_id_raw:
                    raise ValueError("Please select an existing patient or switch to 'New Patient'.")
                patient_id = int(patient_id_raw)

            appt = appointment_service.book_appointment(
                patient_id=patient_id,
                doctor_id=doctor_id,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                reason=reason,
                notes=notes,
            )
            flash(f"Appointment #{appt.id} booked for {appt.appointment_date} at {appt.appointment_time}.", "success")
            return redirect(url_for("appointments.index"))
        except ValueError as err:
            flash(str(err), "danger")

    return render_template(
        "appointments/book.html",
        patients=patients,
        today_date=date.today().isoformat(),
        preselected_patient_id=preselected_patient_id,
    )


@appointments_bp.route("/<int:appointment_id>/arrive", methods=["POST"])
@login_required
def mark_arrived(appointment_id: int):
    """Mark patient as arrived at the clinic."""
    appt = appointment_service.get_appointment(appointment_id)
    if not appt or appt.doctor_id != session.get("doctor_id"):
        flash("Appointment not found.", "warning")
        return redirect(url_for("appointments.index"))

    appointment_service.mark_arrived(appointment_id)
    flash("Patient checked in (Arrived). Ready to fill medical details.", "success")
    return redirect(request.referrer or url_for("appointments.index"))


@appointments_bp.route("/<int:appointment_id>/start-visit")
@login_required
def start_visit(appointment_id: int):
    """
    When patient comes, transition from appointment to filling patient's medical details.
    Automatically marks appointment as Arrived if still Scheduled, then opens the visit form.
    """
    appt = appointment_service.get_appointment(appointment_id)
    if not appt or appt.doctor_id != session.get("doctor_id"):
        flash("Appointment not found.", "warning")
        return redirect(url_for("appointments.index"))

    if appt.status == "Scheduled":
        appointment_service.mark_arrived(appointment_id)

    return redirect(url_for("visits.new_visit", patient_id=appt.patient_id, appointment_id=appt.id))


@appointments_bp.route("/<int:appointment_id>/cancel", methods=["POST"])
@login_required
def cancel_appointment(appointment_id: int):
    """Cancel a scheduled/arrived appointment."""
    appt = appointment_service.get_appointment(appointment_id)
    if not appt or appt.doctor_id != session.get("doctor_id"):
        flash("Appointment not found.", "warning")
        return redirect(url_for("appointments.index"))

    appointment_service.cancel_appointment(appointment_id)
    flash(f"Appointment #{appointment_id} cancelled.", "info")
    return redirect(request.referrer or url_for("appointments.index"))
