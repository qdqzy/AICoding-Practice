"""FastAPI app for the ticket system.

Exposes a CRUD REST API under /api/tickets. Validation is the backend's
authority; the frontend repeats it only as a convenience.
"""

import re
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .db import get_conn, init_db, seed_db

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PRIORITIES = ["high", "medium", "low"]
DEFAULT_PRIORITY = "medium"
TITLE_MAX = 100
DESCRIPTION_MAX = 500
INITIAL_STATUS = "open"

# Legal status transitions. Default-deny: only listed targets are allowed.
TRANSITIONS = {
    "open": {"in-progress"},
    "in-progress": {"resolved"},
    "resolved": {"closed", "in-progress"},
}

STATUSES = ["open", "in-progress", "resolved", "closed"]

CATEGORIES = ["network", "server", "application", "access", "other"]
DEFAULT_CATEGORY = "other"
IMPACTS = ["low", "medium", "high", "critical"]
DEFAULT_IMPACT = "medium"
REPORTER_MAX = 80
ASSIGNEE_MAX = 80
LOCATION_MAX = 80
DUE_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# A ticket code is TKT- plus at least four digits; beyond 9999 it grows to five.
CODE_RE = re.compile(r"^TKT-(\d{4,})$")


# ---------------------------------------------------------------------------
# Ticket code helpers
# ---------------------------------------------------------------------------
def code_from_id(ticket_id: int) -> str:
    return f"TKT-{ticket_id:04d}"


def id_from_code(code: str) -> int | None:
    match = CODE_RE.match(code)
    if not match:
        return None
    return int(match.group(1))


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_assignees() -> list[dict]:
    """Return every assignee from the database as {name, role}."""
    conn = get_conn()
    try:
        rows = conn.execute("SELECT name, role FROM assignee ORDER BY name").fetchall()
    finally:
        conn.close()
    return [{"name": row["name"], "role": row["role"]} for row in rows]


def get_reporters() -> list[dict]:
    """Return every reporter from the database as {name, role}."""
    conn = get_conn()
    try:
        rows = conn.execute("SELECT name, role FROM reporter ORDER BY name").fetchall()
    finally:
        conn.close()
    return [{"name": row["name"], "role": row["role"]} for row in rows]


# ---------------------------------------------------------------------------
# Models and validation
# ---------------------------------------------------------------------------
class TicketIn(BaseModel):
    title: str = ""
    description: str = ""
    priority: str | None = None
    assignee: str = ""
    category: str | None = None
    impact: str | None = None
    reporter: str = ""
    location: str = ""
    due_date: str | None = None


class StatusIn(BaseModel):
    status: str = ""


def validate_ticket(data: TicketIn) -> dict:
    """Return {"errors": {...}, "values": {...}}.

    Errors are keyed by field so the client can show them inline.
    """
    title = data.title.strip() if data.title else ""
    description = data.description.strip() if data.description else ""
    priority = data.priority.strip() if data.priority else None
    assignee = data.assignee.strip() if data.assignee else ""
    category = data.category.strip() if data.category else None
    impact = data.impact.strip() if data.impact else None
    reporter = data.reporter.strip() if data.reporter else ""
    location = data.location.strip() if data.location else ""
    due_date = data.due_date.strip() if data.due_date else None

    errors: dict[str, str] = {}

    if not title:
        errors["title"] = "Title is required"
    elif len(title) > TITLE_MAX:
        errors["title"] = f"Title must be {TITLE_MAX} characters or fewer"

    if not description:
        errors["description"] = "Description is required"
    elif len(description) > DESCRIPTION_MAX:
        errors["description"] = f"Description must be {DESCRIPTION_MAX} characters or fewer"

    if priority is None or priority == "":
        priority = DEFAULT_PRIORITY
    elif priority not in PRIORITIES:
        errors["priority"] = "Priority must be high, medium, or low"

    if not assignee:
        errors["assignee"] = "Assignee is required"
    elif len(assignee) > ASSIGNEE_MAX:
        errors["assignee"] = f"Assignee must be {ASSIGNEE_MAX} characters or fewer"

    if category is None or category == "":
        category = DEFAULT_CATEGORY
    elif category not in CATEGORIES:
        errors["category"] = "Category must be network, server, application, access, or other"

    if impact is None or impact == "":
        impact = DEFAULT_IMPACT
    elif impact not in IMPACTS:
        errors["impact"] = "Impact must be low, medium, high, or critical"

    if len(reporter) > REPORTER_MAX:
        errors["reporter"] = f"Reporter must be {REPORTER_MAX} characters or fewer"

    if len(location) > LOCATION_MAX:
        errors["location"] = f"Location must be {LOCATION_MAX} characters or fewer"

    if due_date is None or due_date == "":
        errors["due_date"] = "Closure deadline is required"
    elif not DUE_DATE_RE.match(due_date):
        errors["due_date"] = "Due date must be in YYYY-MM-DD format"

    return {
        "errors": errors,
        "values": {
            "title": title,
            "description": description,
            "priority": priority,
            "assignee": assignee,
            "category": category,
            "impact": impact,
            "reporter": reporter,
            "location": location,
            "due_date": due_date,
        },
    }


def row_to_ticket(row) -> dict:
    return {
        "code": code_from_id(row["id"]),
        "title": row["title"],
        "description": row["description"],
        "status": row["status"],
        "priority": row["priority"],
        "assignee": row["assignee"],
        "category": row["category"],
        "impact": row["impact"],
        "reporter": row["reporter"],
        "location": row["location"],
        "due_date": row["due_date"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
init_db()
seed_db()

app = FastAPI(title="Ticket System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/stats")
def get_stats():
    conn = get_conn()
    try:
        status_rows = conn.execute(
            "SELECT status, COUNT(*) as cnt FROM ticket GROUP BY status"
        ).fetchall()
        priority_rows = conn.execute(
            "SELECT priority, COUNT(*) as cnt FROM ticket GROUP BY priority"
        ).fetchall()
    finally:
        conn.close()

    status_counts = {s: 0 for s in STATUSES}
    for row in status_rows:
        status_counts[row["status"]] = row["cnt"]

    priority_counts = {p: 0 for p in PRIORITIES}
    for row in priority_rows:
        priority_counts[row["priority"]] = row["cnt"]

    return {"by_status": status_counts, "by_priority": priority_counts}


@app.get("/api/tickets")
def list_tickets(
    status: str | None = None,
    priority: str | None = None,
    assignee: str | None = None,
    q: str | None = None,
):
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM ticket ORDER BY id DESC").fetchall()
    finally:
        conn.close()

    tickets = [row_to_ticket(row) for row in rows]

    if status is not None:
        normalized = status.strip()
        if normalized in STATUSES:
            tickets = [t for t in tickets if t["status"] == normalized]

    if priority is not None:
        normalized = priority.strip()
        if normalized in PRIORITIES:
            tickets = [t for t in tickets if t["priority"] == normalized]

    if assignee is not None:
        normalized = assignee.strip()
        if normalized:
            tickets = [t for t in tickets if t["assignee"] == normalized]

    if q is not None:
        keyword = q.strip().lower()
        if keyword:
            tickets = [
                t
                for t in tickets
                if keyword in t["title"].lower() or keyword in t["description"].lower()
            ]

    return tickets


@app.post("/api/tickets", status_code=201)
def create_ticket(data: TicketIn):
    result = validate_ticket(data)
    if result["errors"]:
        raise HTTPException(status_code=400, detail=result["errors"])

    values = result["values"]
    now = now_iso()
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO ticket (title, description, status, priority, assignee,"
            " category, impact, reporter, location, due_date, created_at, updated_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                values["title"],
                values["description"],
                INITIAL_STATUS,
                values["priority"],
                values["assignee"],
                values["category"],
                values["impact"],
                values["reporter"],
                values["location"],
                values["due_date"],
                now,
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM ticket WHERE id = ?", (cur.lastrowid,)).fetchone()
    finally:
        conn.close()
    return row_to_ticket(row)


@app.get("/api/tickets/{code}")
def get_ticket(code: str):
    ticket_id = id_from_code(code)
    if ticket_id is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM ticket WHERE id = ?", (ticket_id,)).fetchone()
    finally:
        conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return row_to_ticket(row)


@app.put("/api/tickets/{code}")
def update_ticket(code: str, data: TicketIn):
    ticket_id = id_from_code(code)
    if ticket_id is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    result = validate_ticket(data)
    if result["errors"]:
        raise HTTPException(status_code=400, detail=result["errors"])

    values = result["values"]
    now = now_iso()
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE ticket SET title = ?, description = ?, priority = ?, assignee = ?,"
            " category = ?, impact = ?, reporter = ?, location = ?, due_date = ?, updated_at = ?"
            " WHERE id = ?",
            (
                values["title"],
                values["description"],
                values["priority"],
                values["assignee"],
                values["category"],
                values["impact"],
                values["reporter"],
                values["location"],
                values["due_date"],
                now,
                ticket_id,
            ),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Ticket not found")
        row = conn.execute("SELECT * FROM ticket WHERE id = ?", (ticket_id,)).fetchone()
    finally:
        conn.close()
    return row_to_ticket(row)


@app.post("/api/tickets/{code}/status")
def change_status(code: str, data: StatusIn):
    ticket_id = id_from_code(code)
    if ticket_id is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    target = data.status.strip() if data.status else ""

    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM ticket WHERE id = ?", (ticket_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Ticket not found")

        current = row["status"]
        allowed = TRANSITIONS.get(current, set())
        if target not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Illegal transition from {current} to {target}",
            )

        now = now_iso()
        conn.execute(
            "UPDATE ticket SET status = ?, updated_at = ? WHERE id = ?",
            (target, now, ticket_id),
        )
        conn.execute(
            "INSERT INTO ticket_history (ticket_id, old_status, new_status, assignee, changed_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (ticket_id, current, target, row["assignee"], now),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM ticket WHERE id = ?", (ticket_id,)).fetchone()
    finally:
        conn.close()
    return row_to_ticket(updated)


@app.get("/api/assignees")
def list_assignees():
    return get_assignees()


@app.post("/api/assignees", status_code=201)
def add_assignee(name: str, role: str = ""):
    name = name.strip()
    role = role.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name must not be empty")
    if len(name) > 50:
        raise HTTPException(status_code=400, detail="Name too long")
    if len(role) > 80:
        raise HTTPException(status_code=400, detail="Role too long")

    conn = get_conn()
    try:
        existing = conn.execute("SELECT 1 FROM assignee WHERE name = ?", (name,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="Assignee already exists")
        conn.execute("INSERT INTO assignee (name, role) VALUES (?, ?)", (name, role))
        conn.commit()
    finally:
        conn.close()
    return {"name": name, "role": role}


@app.delete("/api/assignees/{name}", status_code=204)
def remove_assignee(name: str):
    conn = get_conn()
    try:
        existing = conn.execute("SELECT 1 FROM assignee WHERE name = ?", (name,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Assignee not found")
        count = conn.execute(
            "SELECT COUNT(*) as cnt FROM ticket WHERE assignee = ?", (name,)
        ).fetchone()
        if count["cnt"] > 0:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot remove: {name} has {count['cnt']} ticket(s) assigned",
            )
        conn.execute("DELETE FROM assignee WHERE name = ?", (name,))
        conn.commit()
    finally:
        conn.close()
    return None


@app.get("/api/reporters")
def list_reporters():
    return get_reporters()


@app.post("/api/reporters", status_code=201)
def add_reporter(name: str, role: str = ""):
    name = name.strip()
    role = role.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name must not be empty")
    if len(name) > 50:
        raise HTTPException(status_code=400, detail="Name too long")
    if len(role) > 80:
        raise HTTPException(status_code=400, detail="Role too long")

    conn = get_conn()
    try:
        existing = conn.execute("SELECT 1 FROM reporter WHERE name = ?", (name,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="Reporter already exists")
        conn.execute("INSERT INTO reporter (name, role) VALUES (?, ?)", (name, role))
        conn.commit()
    finally:
        conn.close()
    return {"name": name, "role": role}


@app.delete("/api/reporters/{name}", status_code=204)
def remove_reporter(name: str):
    conn = get_conn()
    try:
        existing = conn.execute("SELECT 1 FROM reporter WHERE name = ?", (name,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Reporter not found")
        conn.execute("DELETE FROM reporter WHERE name = ?", (name,))
        conn.commit()
    finally:
        conn.close()
    return None


@app.get("/api/tickets/{code}/history")
def get_history(code: str):
    ticket_id = id_from_code(code)
    if ticket_id is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM ticket_history WHERE ticket_id = ? ORDER BY id ASC",
            (ticket_id,),
        ).fetchall()
    finally:
        conn.close()

    return [
        {
            "id": row["id"],
            "old_status": row["old_status"],
            "new_status": row["new_status"],
            "assignee": row["assignee"],
            "changed_at": row["changed_at"],
        }
        for row in rows
    ]


@app.delete("/api/tickets/{code}", status_code=204)
def delete_ticket(code: str):
    ticket_id = id_from_code(code)
    if ticket_id is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM ticket WHERE id = ?", (ticket_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Ticket not found")
    finally:
        conn.close()
    return None
