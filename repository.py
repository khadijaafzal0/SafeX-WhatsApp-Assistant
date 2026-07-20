"""
Small helper functions that wrap common database operations.
Keeps the webhook/route code clean and testable.
"""

from sqlalchemy.orm import joinedload
from database import get_session, User, Message, Ticket, utcnow


def get_or_create_user(phone_number, name=None):
    session = get_session()
    try:
        user = session.query(User).filter_by(phone_number=phone_number).first()
        if user is None:
            user = User(phone_number=phone_number, name=name)
            session.add(user)
            session.commit()
            session.refresh(user)
        else:
            user.last_active = utcnow()
            if name and not user.name:
                user.name = name
            session.commit()
        return user.id
    finally:
        session.close()


def log_message(user_id, sender, body):
    session = get_session()
    try:
        msg = Message(user_id=user_id, sender=sender, body=body)
        session.add(msg)
        session.commit()
    finally:
        session.close()


def get_recent_history(user_id, limit=6):
    """Returns the last `limit` messages for a user, oldest first."""
    session = get_session()
    try:
        rows = (
            session.query(Message)
            .filter_by(user_id=user_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()
        )
        rows.reverse()
        return [(r.sender, r.body) for r in rows]
    finally:
        session.close()


def create_ticket(user_id, last_user_message, subject="WhatsApp support request"):
    session = get_session()
    try:
        # Avoid spamming duplicate open tickets for the same user
        existing = (
            session.query(Ticket)
            .filter_by(user_id=user_id, status="open")
            .first()
        )
        if existing:
            existing.last_user_message = last_user_message
            session.commit()
            return existing.id

        ticket = Ticket(
            user_id=user_id,
            subject=subject,
            last_user_message=last_user_message,
            status="open",
        )
        session.add(ticket)
        session.commit()
        session.refresh(ticket)
        return ticket.id
    finally:
        session.close()


def list_tickets(status=None):
    session = get_session()
    try:
        query = session.query(Ticket).options(joinedload(Ticket.user))
        if status:
            query = query.filter(Ticket.status == status)
        return query.order_by(Ticket.created_at.desc()).all()
    finally:
        session.close()


def update_ticket_status(ticket_id, status, notes=None):
    session = get_session()
    try:
        ticket = session.query(Ticket).get(ticket_id)
        if ticket:
            ticket.status = status
            if notes is not None:
                ticket.notes = notes
            if status == "resolved":
                ticket.resolved_at = utcnow()
            session.commit()
        return ticket is not None
    finally:
        session.close()


def list_conversations():
    """Returns all users with their message count and last activity, for the dashboard."""
    session = get_session()
    try:
        return session.query(User).order_by(User.last_active.desc()).all()
    finally:
        session.close()


def get_conversation(user_id):
    session = get_session()
    try:
        user = session.query(User).get(user_id)
        if not user:
            return None, []
        messages = (
            session.query(Message)
            .filter_by(user_id=user_id)
            .order_by(Message.created_at.asc())
            .all()
        )
        return user, messages
    finally:
        session.close()
