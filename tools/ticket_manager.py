import sqlite3
import uuid
from pathlib import Path
from datetime import datetime


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "outputs" / "hr_tickets.db"


def initialize_database():
    """Create the HR ticket database if it does not exist."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                employee_name TEXT NOT NULL,
                employee_email TEXT,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def create_ticket(
    employee_name,
    employee_email,
    category,
    description
):
    """Create and save a new HR support ticket."""

    initialize_database()

    ticket_id = "PP-" + uuid.uuid4().hex[:8].upper()

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("""
            INSERT INTO tickets (
                ticket_id,
                employee_name,
                employee_email,
                category,
                description,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            ticket_id,
            employee_name,
            employee_email,
            category,
            description,
            "Open",
            created_at
        ))

    return {
        "ticket_id": ticket_id,
        "status": "Open",
        "created_at": created_at
    }


def get_ticket(ticket_id):
    """Retrieve a ticket using its ID."""

    initialize_database()

    ticket_id = ticket_id.strip().upper()

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.row_factory = sqlite3.Row

        ticket = connection.execute("""
            SELECT * FROM tickets
            WHERE ticket_id = ?
        """, (ticket_id,)).fetchone()

    return dict(ticket) if ticket else None

    return dict(ticket) if ticket else None
    # --------------------------------------------------
# 4. INITIALIZE ESCALATION TABLE
# --------------------------------------------------

def initialize_escalations_table():

    initialize_database()

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS escalations (
                escalation_id TEXT PRIMARY KEY,
                ticket_id TEXT NOT NULL UNIQUE,
                reason TEXT NOT NULL,
                status TEXT NOT NULL,
                escalated_at TEXT NOT NULL
            )
        """)


# --------------------------------------------------
# 5. ESCALATE AN HR TICKET
# --------------------------------------------------

def escalate_ticket(ticket_id, reason):

    initialize_escalations_table()

    ticket_id = ticket_id.strip().upper()
    reason = reason.strip()

    if not reason:
        raise ValueError("Escalation reason cannot be empty.")

    ticket = get_ticket(ticket_id)

    if ticket is None:
        return None

    with sqlite3.connect(DATABASE_PATH) as connection:

        existing = connection.execute("""
            SELECT escalation_id, ticket_id, reason,
                   status, escalated_at
            FROM escalations
            WHERE ticket_id = ?
        """, (ticket_id,)).fetchone()

        if existing:
            return {
                "escalation_id": existing[0],
                "ticket_id": existing[1],
                "reason": existing[2],
                "status": existing[3],
                "escalated_at": existing[4]
            }

        escalation_id = "ESC-" + uuid.uuid4().hex[:8].upper()

        escalated_at = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        escalation_status = "Pending HR Review"

        connection.execute("""
            INSERT INTO escalations (
                escalation_id,
                ticket_id,
                reason,
                status,
                escalated_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            escalation_id,
            ticket_id,
            reason,
            escalation_status,
            escalated_at
        ))

        connection.execute("""
            UPDATE tickets
            SET status = ?
            WHERE ticket_id = ?
        """, ("Escalated", ticket_id))

    return {
        "escalation_id": escalation_id,
        "ticket_id": ticket_id,
        "reason": reason,
        "status": escalation_status,
        "escalated_at": escalated_at
    }


# --------------------------------------------------
# 6. RETRIEVE ESCALATION DETAILS
# --------------------------------------------------

def get_escalation(ticket_id):

    initialize_escalations_table()

    ticket_id = ticket_id.strip().upper()

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.row_factory = sqlite3.Row

        result = connection.execute("""
            SELECT *
            FROM escalations
            WHERE ticket_id = ?
        """, (ticket_id,)).fetchone()

        if result is None:
            return None

        return dict(result)
