# Proposal

## Why

The operations team records faults and change requests in chat and spreadsheets; there is no single place to record a ticket with a stable identifier. This change establishes the minimum closed loop: record a ticket and see every ticket.

## What Changes

- Introduce the ticket data model and persist it in SQLite.
- Generate a unique, auto-incrementing ticket code (`TKT-0001`).
- Expose a CRUD REST API under `/api/tickets`.
- Add a minimal React frontend: list, create, edit, delete.

## Capabilities

### New Capabilities

- `ticket-management`: ticket lifecycle from creation through read/update/delete, including ticket code generation and field validation.

### Modified Capabilities

(none)

## Impact

- New backend: FastAPI app + SQLite storage (`ticket.db`) + CRUD routes under `/api/tickets`.
- New frontend: Vite + React + TypeScript, with list/create/edit/delete screens.
- New dependencies: `fastapi`, `uvicorn` (backend); `react`, `react-dom`, `vite`, `typescript` (frontend).

## Out of Scope

- Status transitions (state machine) — next change.
- Priority/assignee filtering and keyword search — next change.
- Theme switching (dark/light) — next change.
- Authentication, users, roles, notifications, attachments, comments, pagination.
