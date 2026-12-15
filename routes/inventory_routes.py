"""
routes/inventory_routes.py - Blueprint for Medicine Dispensary & Stock Management.
Handles medicine cataloging, stock level monitoring, fast adjustments (+/-), and low-stock alerts.
"""

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)
from routes.auth_routes import login_required
from services.inventory_service import InventoryService

inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")
inventory_service = InventoryService()


@inventory_bp.route("/")
@login_required
def index():
    """
    Dispensary stock overview:
    Lists all medicines and prominently surfaces low-stock alert warnings.
    """
    medicines = inventory_service.get_all_medicines()
    low_stock_items = inventory_service.get_low_stock_medicines()

    return render_template(
        "inventory/index.html",
        medicines=medicines,
        low_stock_items=low_stock_items,
    )


@inventory_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_medicine():
    """Add a new pharmaceutical item to the clinic dispensary."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "General").strip()
        unit = request.form.get("unit", "Tablets").strip()
        quantity_raw = request.form.get("quantity", "0").strip()
        min_threshold_raw = request.form.get("min_threshold", "20").strip()

        try:
            quantity = int(quantity_raw) if quantity_raw else 0
            min_threshold = int(min_threshold_raw) if min_threshold_raw else 20

            med = inventory_service.add_medicine(
                name=name,
                category=category,
                unit=unit,
                quantity=quantity,
                min_threshold=min_threshold,
            )
            flash(f"Medicine '{med.name}' added to dispensary inventory!", "success")
            return redirect(url_for("inventory.index"))
        except ValueError as err:
            flash(str(err), "danger")
            return render_template(
                "inventory/form.html",
                is_edit=False,
                medicine={
                    "name": name,
                    "category": category,
                    "unit": unit,
                    "quantity": quantity_raw,
                    "min_threshold": min_threshold_raw,
                },
            )

    return render_template("inventory/form.html", is_edit=False, medicine=None)


@inventory_bp.route("/<int:medicine_id>/edit", methods=["GET", "POST"])
@login_required
def edit_medicine(medicine_id: int):
    """Edit catalog details and alert threshold for a medicine."""
    med = inventory_service.get_medicine(medicine_id)
    if not med:
        flash(f"Medicine #{medicine_id} not found.", "warning")
        return redirect(url_for("inventory.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "General").strip()
        unit = request.form.get("unit", "Tablets").strip()
        quantity_raw = request.form.get("quantity", "0").strip()
        min_threshold_raw = request.form.get("min_threshold", "20").strip()

        try:
            quantity = int(quantity_raw) if quantity_raw else 0
            min_threshold = int(min_threshold_raw) if min_threshold_raw else 20

            inventory_service.update_medicine(
                medicine_id=medicine_id,
                name=name,
                category=category,
                unit=unit,
                quantity=quantity,
                min_threshold=min_threshold,
            )
            flash(f"Medicine '{name}' catalog details updated!", "success")
            return redirect(url_for("inventory.index"))
        except ValueError as err:
            flash(str(err), "danger")
            return render_template(
                "inventory/form.html",
                is_edit=True,
                medicine=med.to_dict(),
            )

    return render_template(
        "inventory/form.html",
        is_edit=True,
        medicine=med.to_dict(),
    )


@inventory_bp.route("/<int:medicine_id>/adjust", methods=["POST"])
@login_required
def adjust_stock(medicine_id: int):
    """
    Fast one-click stock adjustment (e.g. +10, +50, -5, -10).
    Enforces domain rule: inventory can never drop below zero.
    """
    delta_raw = request.form.get("delta", "0").strip()
    try:
        delta = int(delta_raw)
        med = inventory_service.adjust_stock(medicine_id, delta)
        action_word = "restocked" if delta > 0 else "dispensed"
        flash(
            f"Successfully {action_word} {abs(delta)} {med.unit} of {med.name}. Current stock: {med.quantity} {med.unit}.",
            "success",
        )
    except ValueError as err:
        flash(str(err), "danger")

    return redirect(url_for("inventory.index"))


@inventory_bp.route("/<int:medicine_id>/delete", methods=["POST"])
@login_required
def delete_medicine(medicine_id: int):
    """Remove a medicine from the clinic inventory."""
    med = inventory_service.get_medicine(medicine_id)
    if med:
        inventory_service.delete_medicine(medicine_id)
        flash(f"Medicine '{med.name}' removed from dispensary.", "success")
    return redirect(url_for("inventory.index"))
