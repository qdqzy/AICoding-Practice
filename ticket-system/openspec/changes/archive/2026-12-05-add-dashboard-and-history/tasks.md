# Tasks

## 1. Backend stats

- [x] 1.1 Add `GET /api/stats` returning counts by status and by priority

## 2. Backend history

- [x] 2.1 Create `ticket_history` table in `db.py`
- [x] 2.2 Insert a history row in the same transaction as every status change
- [x] 2.3 Add `GET /api/tickets/{code}/history` returning entries oldest-first

## 3. Frontend navigation

- [x] 3.1 Restructure App with a `tab` state: `dashboard`, `tickets`, `create`
- [x] 3.2 Build a top bar component with system name, theme toggle, and tab buttons
- [x] 3.3 Highlight the active tab

## 4. Dashboard page

- [x] 4.1 Fetch stats from `GET /api/stats`
- [x] 4.2 Render status-count cards and priority-count cards
- [x] 4.3 Handle the zero-tickets state

## 5. Create Ticket page

- [x] 5.1 Show TicketForm when the Create tab is active
- [x] 5.2 After successful creation, switch to the Tickets tab

## 6. History timeline

- [x] 6.1 Fetch history from `GET /api/tickets/{code}/history`
- [x] 6.2 Render a timeline in the detail view
- [x] 6.3 Show "no changes yet" when history is empty

## 7. Verification

- [x] 7.1 Exercise stats endpoint for accuracy and zero-state
- [x] 7.2 Verify history entries are created and ordered correctly
- [x] 7.3 Verify tab navigation switches content correctly
- [x] 7.4 Verify the dashboard renders cards for all statuses and priorities
- [x] 7.5 Run `openspec validate add-dashboard-and-history --strict` with zero errors and warnings

## 8. Bug fixes during implementation

- [x] 8.1 `db.py`: changed `conn.execute(SCHEMA)` to `conn.executescript(SCHEMA)` — sqlite3 rejects multiple statements in one execute() call