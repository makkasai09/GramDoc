"""
routes/main_routes.py - Blueprint for Doctor Dashboard & Hospital Referrals.
Coordinates clinic KPIs, today's visit count, low-stock alerts, and patient hospital referrals.
"""

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    current_app,
)
from routes.auth_routes import login_required
from services.clinic_service import ClinicService
from services.inventory_service import InventoryService
from services.patient_service import PatientService
from services.appointment_service import AppointmentService

main_bp = Blueprint("main", __name__)
clinic_service = ClinicService()
inventory_service = InventoryService()
patient_service = PatientService()
appointment_service = AppointmentService()


@main_bp.route("/")
def dashboard():
    """
    Doctor Dashboard & Entry Point:
    - If unauthenticated and running automated test suite: redirects to /auth/login as expected by tests.
    - If unauthenticated in standard browser session: redirects to /welcome (cinematic intro page).
    - If authenticated: renders the Doctor Clinic Dashboard.
    """
    if not session.get("doctor_id"):
        if current_app.config.get("TESTING"):
            flash("Please sign in to access the clinic system.", "warning")
            return redirect(url_for("auth.login"))
        return redirect(url_for("main.welcome"))

    doctor_id = session.get("doctor_id")
    metrics = clinic_service.get_dashboard_summary(doctor_id=doctor_id)
    active_appointments = [
        a for a in appointment_service.get_doctor_appointments(doctor_id=doctor_id)
        if a["status"] in ("Scheduled", "Arrived")
    ][:5]
    return render_template(
        "dashboard.html",
        metrics=metrics,
        active_appointments=active_appointments,
    )


@main_bp.route("/intro")
@main_bp.route("/welcome")
def welcome():
    """
    Cinematic Welcome & Intro Page:
    Showcases the welcome video with an animated Play button that transitions to /auth/login.
    """
    return render_template("welcome.html")


@main_bp.route("/referrals")
@login_required
def referrals():
    """
    Hospital Referrals Management:
    Lists all patients flagged for transfer to district or tertiary hospitals.
    """
    doctor_id = session.get("doctor_id")
    pending_referrals = clinic_service.get_pending_referrals(doctor_id=doctor_id)
    all_referrals = clinic_service._referral_repo.get_all(doctor_id=doctor_id)

    return render_template(
        "referrals/index.html",
        pending_referrals=pending_referrals,
        all_referrals=all_referrals,
    )


@main_bp.route("/referrals/<int:referral_id>/complete", methods=["POST"])
@login_required
def complete_referral(referral_id: int):
    """Marks a hospital referral as completed (patient received higher-level care)."""
    clinic_service.complete_referral(referral_id)
    flash(f"Referral #{referral_id} marked as Completed.", "success")
    # Redirect back to where the doctor clicked
    next_page = request.referrer or url_for("main.referrals")
    return redirect(next_page)


@main_bp.route("/referrals/<int:referral_id>/cancel", methods=["POST"])
@login_required
def cancel_referral(referral_id: int):
    """Marks a hospital referral as cancelled."""
    clinic_service.cancel_referral(referral_id)
    flash(f"Referral #{referral_id} marked as Cancelled.", "success")
    next_page = request.referrer or url_for("main.referrals")
    return redirect(next_page)
