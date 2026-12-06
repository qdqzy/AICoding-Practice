# Design

## Context

Change 5 overhauls the app shell, adds a dashboard and a status-change history. All three are frontend-driven with small backend additions.

## Decisions

### D1 Tab navigation: React state, no router library

Navigation is a component-level `tab` state (`'dashboard' | 'tickets' | 'create'`). No react-router or URL-based routing is added.

- Rationale: the demo has three screens; a router library adds a dependency and complexity with zero UX gain for a single-user app.

### D2 Dashboard stats: `GET /api/stats` with pre-computed counts

The backend counts tickets grouped by status and by priority in two SQL queries and returns them in one response.

- Rationale: a single endpoint keeps the dashboard load fast and the API surface small.

### D3 History: a separate `ticket_history` table, written atomically with status change

When a status change succeeds, a history row is inserted in the same transaction. The history is read-only through the API; no update or delete endpoint exists for it.

- Rationale: append-only history is simpler and auditable; the same-transaction write guarantees no orphan records.

### D4 History table schema

```sql
CREATE TABLE IF NOT EXISTS ticket_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id INTEGER NOT NULL,
    old_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    assignee TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES ticket(id)
);
```

The `assignee` is captured at the time of the status change from the ticket's current assignee value.

### D5 Create Ticket as a tab

The "Create" tab renders the `TicketForm` component as the main page content (same form as before, but in its own tab context). After successful creation the app switches to the Tickets tab to show the list.

### D6 Top bar layout

A fixed header row with system name + theme toggle on the left, and tab buttons below. The theme toggle shows 🌙/☀️ as before.

## Risks / Trade-offs

| Risk | Impact | Mitigation |
| --- | --- | --- |
| History table grows unbounded | Large DB over time | Accepted — demo dataset stays tiny |
| No user identity in history | Cannot attribute changes to a person | Assignee name is recorded; good enough for demo |