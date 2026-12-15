"""
routes/auth_routes.py - Authentication blueprint and route protection decorator.
Handles doctor login, registration, logout, and session lifecycle.
"""

from functools import wraps
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
)
from services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
auth_service = AuthService()


def login_required(view_func):
    """
    Decorator for protecting doctor-only routes.
    Redirects unauthenticated visitors to the login page.
    """
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("doctor_id"):
            flash("Please sign in to access the clinic system.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)

    return wrapped_view


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Doctor registration page and submission handler."""
    # If already logged in, redirect straight to dashboard
    if session.get("doctor_id"):
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        specialization = request.form.get("specialization", "General Physician").strip()

        try:
            auth_service.register_doctor(
                name=name,
                phone=phone,
                email=email,
                password=password,
                specialization=specialization,
            )
            flash("Registration successful! You may now sign in with your credentials.", "success")
            return redirect(url_for("auth.login"))
        except ValueError as err:
            flash(str(err), "danger")
            return render_template(
                "auth/register.html",
                name=name,
                phone=phone,
                email=email,
                specialization=specialization,
            )

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Doctor login page and credential verification."""
    # If already logged in, redirect to dashboard
    if session.get("doctor_id"):
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        doctor = auth_service.authenticate(email, password)
        if doctor:
            # Establish doctor session
            session.clear()
            session["doctor_id"] = doctor.id
            session["doctor_name"] = doctor.name
            session["doctor_email"] = doctor.email
            session["doctor_spec"] = doctor.specialization

            greeting_name = doctor.name if doctor.name.startswith("Dr.") else f"Dr. {doctor.name}"
            flash(f"Welcome back, {greeting_name}!", "success")
            return redirect(url_for("main.dashboard"))
        else:
            flash("Invalid email or password. Please check your credentials.", "danger")
            return render_template("auth/login.html", email=email)

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    """Clears doctor session and returns to login."""
    session.clear()
    flash("You have been signed out successfully.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """View and edit doctor profile details."""
    doctor_id = session.get("doctor_id")
    doctor = auth_service.get_doctor_by_id(doctor_id)
    if not doctor:
        flash("Doctor account not found.", "danger")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        specialization = request.form.get("specialization", "General Physician").strip()
        new_password = request.form.get("new_password", "").strip()

        try:
            updated_doctor = auth_service.update_doctor_profile(
                doctor_id=doctor_id,
                name=name,
                phone=phone,
                specialization=specialization,
                new_password=new_password if new_password else None,
            )
            # Update session variables immediately
            session["doctor_name"] = updated_doctor.name
            session["doctor_spec"] = updated_doctor.specialization

            flash("Profile details updated successfully!", "success")
            return redirect(url_for("auth.profile"))
        except ValueError as err:
            flash(str(err), "danger")

    return render_template("auth/profile.html", doctor=doctor)
