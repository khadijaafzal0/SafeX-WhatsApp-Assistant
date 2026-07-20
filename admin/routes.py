from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash

import config
from repository import (
    list_tickets,
    update_ticket_status,
    list_conversations,
    get_conversation,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin.login"))
        return view_func(*args, **kwargs)
    return wrapped


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == config.ADMIN_USERNAME and password == config.ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("admin.dashboard"))

        flash("Invalid username or password")

    return render_template("admin/login.html")


@admin_bp.route("/logout")
def logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@login_required
def dashboard():
    open_tickets = list_tickets(status="open")
    return render_template("admin/dashboard.html", tickets=open_tickets)


@admin_bp.route("/tickets")
@login_required
def tickets():
    status_filter = request.args.get("status", "open")
    status_filter = None if status_filter == "all" else status_filter
    all_tickets = list_tickets(status=status_filter)
    return render_template("admin/tickets.html", tickets=all_tickets, current_filter=request.args.get("status", "open"))


@admin_bp.route("/tickets/<int:ticket_id>/status", methods=["POST"])
@login_required
def change_ticket_status(ticket_id):
    new_status = request.form.get("status")
    notes = request.form.get("notes")
    update_ticket_status(ticket_id, new_status, notes=notes)
    return redirect(url_for("admin.tickets"))


@admin_bp.route("/conversations")
@login_required
def conversations():
    users = list_conversations()
    return render_template("admin/conversations.html", users=users)


@admin_bp.route("/conversations/<int:user_id>")
@login_required
def conversation_detail(user_id):
    user, messages = get_conversation(user_id)
    if not user:
        return redirect(url_for("admin.conversations"))
    return render_template("admin/conversation_detail.html", user=user, messages=messages)
