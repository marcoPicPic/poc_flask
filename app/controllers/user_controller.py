"""Blueprint exposing CRUD operations for users."""

from __future__ import annotations

from io import StringIO

from flask import (
    Blueprint,
    Response,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from app.forms.user import UserFilterForm, UserForm
from app.services.user_service import UserService

user_bp = Blueprint("users", __name__)
user_service = UserService()


@user_bp.route("/")
def list_users():
    """List view with optional filters."""

    filter_form = UserFilterForm(request.args)
    users = user_service.list_users(
        search=filter_form.query.data or None,
        locale=filter_form.locale.data or None,
    )
    return render_template(
        "users/list.html",
        users=users,
        filter_form=filter_form,
        stats=user_service.statistics(),
    )


@user_bp.route("/create", methods=["GET", "POST"])
def create_user():
    """Display and process the creation form."""

    form = UserForm()
    if form.validate_on_submit():
        payload = {
            "email": form.email.data,
            "first_name": form.first_name.data,
            "last_name": form.last_name.data,
            "locale": form.locale.data,
            "active": form.active.data,
            "password": form.password.data,
        }
        try:
            user_service.create_user(payload)
            flash("Utilisateur créé avec succès.", "success")
            return redirect(url_for("users.list_users"))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("users/form.html", form=form, editing=False)


@user_bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
def edit_user(user_id: int):
    """Edition d'un utilisateur."""

    user = user_service.get(user_id)
    if not user:
        flash("Utilisateur introuvable.", "warning")
        return redirect(url_for("users.list_users"))

    form = UserForm(obj=user, require_password=False)
    form.password.data = ""
    if form.validate_on_submit():
        payload = {
            "email": form.email.data,
            "first_name": form.first_name.data,
            "last_name": form.last_name.data,
            "locale": form.locale.data,
            "active": form.active.data,
            "password": form.password.data,
        }
        try:
            user_service.update_user(user, payload)
            flash("Utilisateur mis à jour.", "success")
            return redirect(url_for("users.list_users"))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("users/form.html", form=form, editing=True)


@user_bp.route("/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id: int):
    """Remove a user from the database."""

    user = user_service.get(user_id)
    if not user:
        flash("Utilisateur introuvable.", "warning")
    else:
        user_service.delete_user(user)
        flash("Utilisateur supprimé.", "info")

    return redirect(url_for("users.list_users"))


@user_bp.route("/export.csv")
def export_users():
    """Export users as CSV thanks to pandas."""

    df = user_service.to_dataframe(user_service.list_users())
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)

    return Response(
        csv_buffer.getvalue(),
        headers={
            "Content-Type": "text/csv; charset=utf-8",
            "Content-Disposition": "attachment; filename=users.csv",
        },
    )
