# Design

## Context

This change builds the ticket data model and CRUD loop with a Vite + React frontend and a FastAPI + SQLite backend. The system is a training demo, so correctness of observable behavior matters more than scale, but boundary behavior must be real.

## Decisions

### D1 Storage: SQLite via the `sqlite3` standard library

Use the Python `sqlite3` standard library directly — no ORM. The database file is `ticket.db`; the schema is created idempotently on startup.

- Rationale: zero extra dependencies, and the SQL stays readable for a training audience.
- The `ticket` table has an `id INTEGER PRIMARY KEY AUTOINCREMENT` plus the business columns.

### D2 Ticket code: derived from the autoincrement id, not stored

The ticket code is derived as `TKT-{id:04d}` from the autoincrement row id, rather than stored in a column.

- Rationale: the code is a pure function of the id, so it can never drift from it. `AUTOINCREMENT` guarantees the id is monotonically increasing and never reused, which gives "deleted codes are not reused" for free.
- The API layer converts between code and id with two helpers: `code_from_id(id)` and `id_from_code(code)`. A code that does not match `TKT-(\d+)` is treated as not found.
- Boundary: when the id exceeds 9999 the code naturally becomes `TKT-10000` (five digits) — no truncation, no wrap.

### D3 API: `/api/tickets` with code as the resource identifier

Routes: `POST /api/tickets` (create), `GET /api/tickets` (list), `GET /api/tickets/{code}` (get), `PUT /api/tickets/{code}` (update), `DELETE /api/tickets/{code}` (delete). The resource is addressed by the human-facing code, not the internal id.

- Rationale: the code is what a user sees and pastes; the id is an implementation detail.

### D4 Validation: backend is the sole authority

All field validation happens in the backend and returns HTTP 400 with a message on failure. The frontend performs the same checks only as a convenience and never as the enforcement layer.

- Rationale: the spec's boundary scenarios ("invalid priority rejected") must hold even when a request is constructed directly, so enforcement cannot live in the UI.

### D5 Frontend/backend split: Vite proxy

The frontend runs on Vite's dev server (5173) and proxies `/api` to the backend on 8000. The frontend has no backend URL baked in.

- Rationale: one origin during development, no CORS complexity at runtime.

### D6 Update semantics: title/description/priority/assignee only

`PUT` updates title, description, priority, and assignee. Status and code are not writable in this change — the state machine arrives in the next change, so a created ticket stays `open`.

- Rationale: keeps this change's boundary crisp; status transitions are a distinct behavior increment.

## Risks / Trade-offs

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Deriving code from id exposes gaps after deletes | Codes look non-contiguous (`TKT-0001`, `TKT-0003`) | Accepted — the spec requires codes not be reused, not that they be contiguous |
| No pagination on list | Large lists become slow | Accepted — out of scope; dataset is tiny for a demo |
| `sqlite3` connection per request | Concurrency limits | Accepted — single-user demo; a per-request connection is fine |
