"""SQLite storage for the ticket system.

The database lives in `backend/ticket.db`. The schema is created idempotently
so the app starts against an empty file without a separate migration step.
Older databases get the newer columns added in place.
"""

import os
import shutil
import sqlite3
from pathlib import Path

# The live database. Set TICKET_DB to point tests at a throwaway file so
# verification runs never touch real data.
DB_PATH = Path(
    os.environ.get("TICKET_DB")
    or (Path(__file__).resolve().parent.parent / "ticket.db")
)


def backup_db() -> None:
    """Keep a one-level backup of the database from before this start."""
    if DB_PATH.exists() and DB_PATH.stat().st_size > 0:
        backup = DB_PATH.with_name(DB_PATH.name + ".bak")
        try:
            shutil.copy2(DB_PATH, backup)
        except OSError:
            pass

SCHEMA = """
CREATE TABLE IF NOT EXISTS ticket (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL,
    priority TEXT NOT NULL,
    assignee TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'other',
    impact TEXT NOT NULL DEFAULT 'medium',
    reporter TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    due_date TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ticket_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id INTEGER NOT NULL,
    old_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    assignee TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES ticket(id)
);

CREATE TABLE IF NOT EXISTS assignee (
    name TEXT PRIMARY KEY,
    role TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS reporter (
    name TEXT PRIMARY KEY,
    role TEXT NOT NULL DEFAULT ''
);
"""

# Columns added after the first release. Each entry is (column, DDL fragment).
TICKET_COLUMN_MIGRATIONS = [
    ("category", "category TEXT NOT NULL DEFAULT 'other'"),
    ("impact", "impact TEXT NOT NULL DEFAULT 'medium'"),
    ("reporter", "reporter TEXT NOT NULL DEFAULT ''"),
    ("location", "location TEXT NOT NULL DEFAULT ''"),
    ("due_date", "due_date TEXT"),
]

# People tables only ever gained a `role` column.
PEOPLE_TABLES = ["assignee", "reporter"]

SEED_ASSIGNEES = [
    ("Alex", "Network engineer"),
    ("Blake", "Systems engineer"),
    ("Casey", "Application support"),
    ("Dana", "Service desk"),
]

SEED_REPORTERS = [
    ("NOC shift lead", "Shift supervisor"),
    ("Field engineer", "Field operations"),
    ("Change manager", "Change management"),
]


def get_conn() -> sqlite3.Connection:
    """Open a connection with row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def seed_db() -> None:
    """Insert default people, filling in a role when the row has none yet."""
    conn = get_conn()
    try:
        for table, rows in (
            ("assignee", SEED_ASSIGNEES),
            ("reporter", SEED_REPORTERS),
        ):
            for name, role in rows:
                conn.execute(
                    f"INSERT INTO {table} (name, role) VALUES (?, ?)"
                    f" ON CONFLICT(name) DO UPDATE SET role ="
                    f" CASE WHEN {table}.role = '' THEN excluded.role ELSE {table}.role END",
                    (name, role),
                )
        conn.commit()
    finally:
        conn.close()


def migrate_db() -> None:
    """Add columns introduced after the first release to an existing database."""
    conn = get_conn()
    try:
        existing = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(ticket)").fetchall()
        }
        for column, ddl in TICKET_COLUMN_MIGRATIONS:
            if column not in existing:
                conn.execute(f"ALTER TABLE ticket ADD COLUMN {ddl}")

        for table in PEOPLE_TABLES:
            columns = {
                row["name"]
                for row in conn.execute(f"PRAGMA table_info({table})").fetchall()
            }
            if "role" not in columns:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN role TEXT NOT NULL DEFAULT ''")

        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create the schema if it does not exist yet, then migrate older tables."""
    backup_db()
    conn = get_conn()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()
    migrate_db()
